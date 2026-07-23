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
};

export const ORDER_STATUS_LABEL: Record<string, string> = {
  aguardando_pagamento: "Aguardando pagamento",
  pago: "Pago",
  pagamento_recusado: "Pagamento recusado",
  cancelado: "Cancelado",
};

export const METODO_LABEL: Record<string, string> = {
  pix: "PIX",
  cartao: "Cartão de crédito",
  boleto: "Boleto",
};
