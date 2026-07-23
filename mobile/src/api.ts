import AsyncStorage from "@react-native-async-storage/async-storage";
import { API_BASE } from "./config";

const ACCESS_KEY = "malta.access";
const REFRESH_KEY = "malta.refresh";

export const tokens = {
  async save(access: string, refresh: string) {
    await AsyncStorage.multiSet([
      [ACCESS_KEY, access],
      [REFRESH_KEY, refresh],
    ]);
  },
  getAccess: () => AsyncStorage.getItem(ACCESS_KEY),
  getRefresh: () => AsyncStorage.getItem(REFRESH_KEY),
  async clear() {
    await AsyncStorage.multiRemove([ACCESS_KEY, REFRESH_KEY]);
  },
};

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

export interface User {
  id: number;
  nome: string;
  email: string;
  tipo: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  user: User;
}

let refreshing: Promise<boolean> | null = null;

async function tryRefresh(): Promise<boolean> {
  if (!refreshing) {
    refreshing = (async () => {
      const refresh = await tokens.getRefresh();
      if (!refresh) return false;
      const res = await fetch(`${API_BASE}/api/auth/refresh`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: refresh }),
      });
      if (!res.ok) {
        await tokens.clear();
        return false;
      }
      const body: TokenResponse = await res.json();
      await tokens.save(body.access_token, body.refresh_token);
      return true;
    })().finally(() => {
      refreshing = null;
    });
  }
  return refreshing;
}

export async function apiFetch<T>(path: string, options: RequestInit = {}, retry = true): Promise<T> {
  const headers: Record<string, string> = { ...(options.headers as Record<string, string>) };
  if (options.body) headers["Content-Type"] = "application/json";
  const access = await tokens.getAccess();
  if (access) headers["Authorization"] = `Bearer ${access}`;

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (res.status === 401 && retry && (await tryRefresh())) {
    return apiFetch<T>(path, options, false);
  }
  if (!res.ok) {
    let msg = `Erro ${res.status}`;
    try {
      const b = await res.json();
      if (typeof b.detail === "string") msg = b.detail;
    } catch {
      /* corpo não-JSON */
    }
    throw new ApiError(res.status, msg);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

// ---------- endpoints ----------

export const authApi = {
  async login(email: string, senha: string): Promise<User> {
    const body = await apiFetch<TokenResponse>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, senha }),
    });
    await tokens.save(body.access_token, body.refresh_token);
    return body.user;
  },
  me: () => apiFetch<User>("/api/auth/me"),
  async logout() {
    await tokens.clear();
  },
};

export interface ProductListItem {
  id: number;
  nome: string;
  slug: string;
  marca: { nome: string } | null;
  imagem: string | null;
  preco_vigente_centavos: number | null;
  em_promocao: boolean;
}

export interface Variant {
  id: number;
  sku: string;
  atributos: Record<string, string>;
  preco_vigente_centavos: number;
  ativo: boolean;
}

export interface Product {
  id: number;
  nome: string;
  slug: string;
  descricao: string | null;
  imagens: { url: string }[];
  variantes: Variant[];
}

export const catalogApi = {
  produtos: () => apiFetch<{ items: ProductListItem[] }>("/api/produtos"),
  produto: (slug: string) => apiFetch<Product>(`/api/produtos/${slug}`),
  disponibilidade: (varianteId: number) =>
    apiFetch<{ disponivel: number }>(`/api/variantes/${varianteId}/disponibilidade`),
};

export interface Cart {
  itens: {
    variante_id: number;
    produto_nome: string;
    variante_label: string;
    preco_unitario_centavos: number;
    quantidade: number;
    subtotal_centavos: number;
  }[];
  subtotal_centavos: number;
  frete_centavos: number;
  total_centavos: number;
  total_itens: number;
  tem_indisponivel: boolean;
}

export const cartApi = {
  get: () => apiFetch<Cart>("/api/carrinho"),
  add: (variante_id: number, quantidade = 1) =>
    apiFetch<Cart>("/api/carrinho/itens", {
      method: "POST",
      body: JSON.stringify({ variante_id, quantidade }),
    }),
  remove: (variante_id: number) =>
    apiFetch<Cart>(`/api/carrinho/itens/${variante_id}`, { method: "DELETE" }),
};

export interface Address {
  id: number;
  apelido: string;
  logradouro: string;
  numero: string;
  cidade: string;
  uf: string;
  padrao: boolean;
}

export interface Order {
  id: number;
  status: string;
  total_centavos: number;
  metodo_pagamento: string;
  pagamento: { pix_copia_cola: string | null; boleto_linha_digitavel: string | null } | null;
}

export const orderApi = {
  enderecos: () => apiFetch<Address[]>("/api/conta/enderecos"),
  checkout: (endereco_id: number, metodo: string) =>
    apiFetch<Order>("/api/checkout", {
      method: "POST",
      body: JSON.stringify({ endereco_id, metodo, cartao: null }),
    }),
  get: (id: number) => apiFetch<Order>(`/api/pedidos/${id}`),
  simular: (id: number, aprovar: boolean) =>
    apiFetch<Order>(`/api/pedidos/${id}/simular-pagamento`, {
      method: "POST",
      body: JSON.stringify({ aprovar }),
    }),
};

export const STATUS_LABEL: Record<string, string> = {
  aguardando_pagamento: "Aguardando pagamento",
  pago: "Pago",
  em_separacao: "Em separação",
  enviado: "Enviado",
  entregue: "Entregue",
  pagamento_recusado: "Pagamento recusado",
  cancelado: "Cancelado",
  devolvido: "Devolvido",
};
