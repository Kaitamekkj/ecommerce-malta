import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ORDER_STATUS_LABEL, orderApi } from "../../services/order";
import { formatBRL } from "../../utils/money";
import type { OrderListItem } from "../../types/order";

const STATUS_CLASS: Record<string, string> = {
  aguardando_pagamento: "stock-low",
  pago: "stock-ok",
  pagamento_recusado: "stock-out",
  cancelado: "stock-out",
};

export default function PedidosTab() {
  const [pedidos, setPedidos] = useState<OrderListItem[] | null>(null);

  useEffect(() => {
    orderApi.list().then(setPedidos).catch(() => setPedidos([]));
  }, []);

  if (pedidos === null) return <p className="empty">Carregando...</p>;
  if (pedidos.length === 0) return <p className="empty">Você ainda não fez nenhum pedido.</p>;

  return (
    <ul className="order-list">
      {pedidos.map((p) => (
        <li key={p.id}>
          <Link to={`/pedido/${p.id}`} className="order-list-item">
            <div>
              <strong>Pedido #{p.id}</strong>
              <small>{new Date(p.created_at).toLocaleDateString("pt-BR")}</small>
            </div>
            <span className={`stock-badge ${STATUS_CLASS[p.status]}`}>
              {ORDER_STATUS_LABEL[p.status]}
            </span>
            <strong>{formatBRL(p.total_centavos)}</strong>
          </Link>
        </li>
      ))}
    </ul>
  );
}
