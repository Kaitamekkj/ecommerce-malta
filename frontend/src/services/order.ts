import { apiFetch } from "./api";
import type { CardData, MetodoPagamento, Order, OrderListItem } from "../types/order";

export const orderApi = {
  checkout: (endereco_id: number, metodo: MetodoPagamento, cartao?: CardData) =>
    apiFetch<Order>("/api/checkout", {
      method: "POST",
      body: JSON.stringify({ endereco_id, metodo, cartao: cartao ?? null }),
    }),

  get: (id: number) => apiFetch<Order>(`/api/pedidos/${id}`),

  list: () => apiFetch<OrderListItem[]>("/api/pedidos"),

  simular: (id: number, aprovar: boolean) =>
    apiFetch<Order>(`/api/pedidos/${id}/simular-pagamento`, {
      method: "POST",
      body: JSON.stringify({ aprovar }),
    }),

  cancelar: (id: number, motivo?: string) =>
    apiFetch<Order>(`/api/pedidos/${id}/cancelar`, {
      method: "POST",
      body: JSON.stringify({ motivo: motivo ?? null }),
    }),

  // ações de staff
  separar: (id: number) =>
    apiFetch<Order>(`/api/admin/pedidos/${id}/separar`, { method: "POST" }),
  enviar: (id: number, codigo_rastreio: string, transportadora?: string) =>
    apiFetch<Order>(`/api/admin/pedidos/${id}/enviar`, {
      method: "POST",
      body: JSON.stringify({ codigo_rastreio, transportadora: transportadora ?? null }),
    }),
  entregar: (id: number) =>
    apiFetch<Order>(`/api/admin/pedidos/${id}/entregar`, { method: "POST" }),
  devolver: (id: number, motivo?: string) =>
    apiFetch<Order>(`/api/admin/pedidos/${id}/devolver`, {
      method: "POST",
      body: JSON.stringify({ motivo: motivo ?? null }),
    }),
};

export const ORDER_STATUS_LABEL: Record<string, string> = {
  aguardando_pagamento: "Aguardando pagamento",
  pago: "Pago",
  em_separacao: "Em separação",
  enviado: "Enviado",
  entregue: "Entregue",
  pagamento_recusado: "Pagamento recusado",
  cancelado: "Cancelado",
  devolvido: "Devolvido",
};

export const METODO_LABEL: Record<string, string> = {
  pix: "PIX",
  cartao: "Cartão de crédito",
  boleto: "Boleto",
};
