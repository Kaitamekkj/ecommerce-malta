import { apiFetch } from "./api";
import type { User } from "../types/auth";
import type { Address, AddressInput, CashbackSummary, FavoriteItem } from "../types/customer";

export const contaApi = {
  updatePerfil: (data: { nome: string; telefone?: string }) =>
    apiFetch<User>("/api/conta/perfil", { method: "PUT", body: JSON.stringify(data) }),

  changeSenha: (senha_atual: string, senha_nova: string) =>
    apiFetch<void>("/api/conta/senha", {
      method: "PUT",
      body: JSON.stringify({ senha_atual, senha_nova }),
    }),

  listEnderecos: () => apiFetch<Address[]>("/api/conta/enderecos"),

  createEndereco: (data: AddressInput) =>
    apiFetch<Address>("/api/conta/enderecos", { method: "POST", body: JSON.stringify(data) }),

  updateEndereco: (id: number, data: AddressInput) =>
    apiFetch<Address>(`/api/conta/enderecos/${id}`, {
      method: "PUT",
      body: JSON.stringify(data),
    }),

  deleteEndereco: (id: number) =>
    apiFetch<void>(`/api/conta/enderecos/${id}`, { method: "DELETE" }),

  listFavoritos: () => apiFetch<FavoriteItem[]>("/api/conta/favoritos"),

  listFavoritoIds: () => apiFetch<number[]>("/api/conta/favoritos/ids"),

  toggleFavorito: (produto_id: number) =>
    apiFetch<{ produto_id: number; favoritado: boolean }>("/api/conta/favoritos", {
      method: "POST",
      body: JSON.stringify({ produto_id }),
    }),

  getCashback: () => apiFetch<CashbackSummary>("/api/conta/cashback"),
};
