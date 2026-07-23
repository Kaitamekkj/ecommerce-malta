import { apiFetch } from "./api";
import type { Category, Product, ProductListResponse } from "../types/catalog";

export const catalogApi = {
  getProdutos(params: { q?: string; categoria?: string; page?: number } = {}) {
    const search = new URLSearchParams();
    if (params.q) search.set("q", params.q);
    if (params.categoria) search.set("categoria", params.categoria);
    if (params.page) search.set("page", String(params.page));
    const qs = search.toString();
    return apiFetch<ProductListResponse>(`/api/produtos${qs ? `?${qs}` : ""}`);
  },

  getProduto: (slug: string) => apiFetch<Product>(`/api/produtos/${slug}`),

  getCategorias: () => apiFetch<Category[]>("/api/categorias"),
};
