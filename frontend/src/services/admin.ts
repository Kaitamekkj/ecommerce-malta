import { apiFetch } from "./api";
import type { ProductListResponse, Product } from "../types/catalog";
import type { OrderAdminItem } from "../types/order";

export interface DashboardData {
  pedidos_por_status: Record<string, number>;
  total_pedidos: number;
  receita_centavos: number;
  total_produtos: number;
  produtos_ativos: number;
  alertas_estoque: number;
  pedidos_recentes: { id: number; status: string; total_centavos: number; created_at: string }[];
}

export interface Coupon {
  id: number;
  codigo: string;
  tipo: "percentual" | "fixo";
  valor: number;
  valor_minimo_centavos: number | null;
  uso_maximo: number | null;
  usos: number;
  ativo: boolean;
  validade_inicio: string | null;
  validade_fim: string | null;
}

export interface Supplier {
  id: number;
  nome: string;
  email: string | null;
  telefone: string | null;
  api_url: string | null;
  tempo_entrega_dias: number | null;
  ativo: boolean;
}

export interface StockItem {
  id: number;
  variante_id: number;
  origem: string;
  fornecedor_id: number | null;
  quantidade: number;
  reservado: number;
  disponivel: number;
  estoque_minimo: number;
  abaixo_do_minimo: boolean;
}

export interface SupplierOrder {
  id: number;
  pedido_id: number;
  fornecedor_id: number | null;
  external_id: string;
  status: string;
  codigo_rastreio: string | null;
  custo_centavos: number;
  created_at: string;
}

export interface SyncResult {
  atualizados: number;
  mensagem: string;
}

export interface BarcodeLookup {
  codigo_barras: string;
  encontrado: boolean;
  nome: string | null;
  marca: string | null;
  imagem: string | null;
}

export const adminApi = {
  dashboard: () => apiFetch<DashboardData>("/api/admin/dashboard"),

  listPedidos: () => apiFetch<OrderAdminItem[]>("/api/admin/pedidos"),

  listProdutos: (q?: string) =>
    apiFetch<ProductListResponse>(`/api/admin/produtos${q ? `?q=${encodeURIComponent(q)}` : ""}`),
  getProduto: (id: number) => apiFetch<Product>(`/api/admin/produtos/${id}`),
  createProduto: (data: Record<string, unknown>) =>
    apiFetch<Product>("/api/admin/produtos", { method: "POST", body: JSON.stringify(data) }),
  updateProduto: (id: number, data: Record<string, unknown>) =>
    apiFetch<Product>(`/api/admin/produtos/${id}`, { method: "PUT", body: JSON.stringify(data) }),

  createVariante: (produtoId: number, data: Record<string, unknown>) =>
    apiFetch(`/api/admin/produtos/${produtoId}/variantes`, {
      method: "POST",
      body: JSON.stringify(data),
    }),
  addImagem: (produtoId: number, url: string, alt?: string) =>
    apiFetch(`/api/admin/produtos/${produtoId}/imagens`, {
      method: "POST",
      body: JSON.stringify({ url, alt: alt ?? null, ordem: 0 }),
    }),

  listStock: (varianteId: number) =>
    apiFetch<StockItem[]>(`/api/admin/estoque/variantes/${varianteId}/itens`),
  createStockItem: (varianteId: number, estoqueMinimo: number) =>
    apiFetch<StockItem>("/api/admin/estoque/itens", {
      method: "POST",
      body: JSON.stringify({ variante_id: varianteId, origem: "fisico", estoque_minimo: estoqueMinimo }),
    }),
  entradaStock: (itemId: number, quantidade: number, motivo?: string) =>
    apiFetch<StockItem>(`/api/admin/estoque/itens/${itemId}/entrada`, {
      method: "POST",
      body: JSON.stringify({ quantidade, motivo: motivo ?? null }),
    }),
  alertas: () => apiFetch<StockItem[]>("/api/admin/estoque/alertas"),

  listCupons: () => apiFetch<Coupon[]>("/api/admin/cupons"),
  createCupom: (data: Record<string, unknown>) =>
    apiFetch<Coupon>("/api/admin/cupons", { method: "POST", body: JSON.stringify(data) }),

  listFornecedores: () => apiFetch<Supplier[]>("/api/admin/fornecedores"),
  createFornecedor: (data: Record<string, unknown>) =>
    apiFetch<Supplier>("/api/admin/fornecedores", { method: "POST", body: JSON.stringify(data) }),

  // dropshipping
  listSupplierOrders: () => apiFetch<SupplierOrder[]>("/api/admin/dropshipping/pedidos"),
  syncEstoque: () =>
    apiFetch<SyncResult>("/api/admin/dropshipping/sincronizar-estoque", { method: "POST" }),
  syncPrecos: () =>
    apiFetch<SyncResult>("/api/admin/dropshipping/sincronizar-precos", { method: "POST" }),
  syncRastreio: () =>
    apiFetch<SyncResult>("/api/admin/dropshipping/sincronizar-rastreio", { method: "POST" }),

  buscarCodigoBarras: (codigo: string) =>
    apiFetch<BarcodeLookup>(`/api/admin/codigo-barras/${encodeURIComponent(codigo)}`),

  listCategorias: () => apiFetch<{ id: number; nome: string; slug: string }[]>("/api/categorias"),
  listMarcas: () => apiFetch<{ id: number; nome: string; slug: string }[]>("/api/marcas"),
  createCategoria: (nome: string, slug: string) =>
    apiFetch("/api/admin/categorias", { method: "POST", body: JSON.stringify({ nome, slug }) }),
  createMarca: (nome: string, slug: string) =>
    apiFetch("/api/admin/marcas", { method: "POST", body: JSON.stringify({ nome, slug }) }),
};
