import { apiFetch } from "./api";
import type { Cart } from "../types/cart";

export const cartApi = {
  get: () => apiFetch<Cart>("/api/carrinho"),

  addItem: (variante_id: number, quantidade = 1) =>
    apiFetch<Cart>("/api/carrinho/itens", {
      method: "POST",
      body: JSON.stringify({ variante_id, quantidade }),
    }),

  updateItem: (variante_id: number, quantidade: number) =>
    apiFetch<Cart>(`/api/carrinho/itens/${variante_id}`, {
      method: "PUT",
      body: JSON.stringify({ quantidade }),
    }),

  removeItem: (variante_id: number) =>
    apiFetch<Cart>(`/api/carrinho/itens/${variante_id}`, { method: "DELETE" }),

  applyCoupon: (codigo: string) =>
    apiFetch<Cart>("/api/carrinho/cupom", { method: "POST", body: JSON.stringify({ codigo }) }),

  removeCoupon: () => apiFetch<Cart>("/api/carrinho/cupom", { method: "DELETE" }),

  setShipping: (cep: string) =>
    apiFetch<Cart>("/api/carrinho/frete", { method: "POST", body: JSON.stringify({ cep }) }),
};
