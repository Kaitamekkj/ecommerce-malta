import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { adminApi } from "../../services/admin";
import { METODO_LABEL, ORDER_STATUS_LABEL } from "../../services/order";
import { formatBRL } from "../../utils/money";
import type { OrderAdminItem } from "../../types/order";

const STATUS_CLASS: Record<string, string> = {
  aguardando_pagamento: "stock-low",
  pago: "stock-ok",
  em_separacao: "stock-low",
  enviado: "stock-low",
  entregue: "stock-ok",
  pagamento_recusado: "stock-out",
  cancelado: "stock-out",
  devolvido: "stock-out",
};

export default function AdminOrders() {
  const [pedidos, setPedidos] = useState<OrderAdminItem[]>([]);
  const [filtro, setFiltro] = useState<string>("todos");

  useEffect(() => {
    adminApi.listPedidos().then(setPedidos).catch(() => undefined);
  }, []);

  const statusDisponiveis = useMemo(
    () => ["todos", ...Array.from(new Set(pedidos.map((p) => p.status)))],
    [pedidos]
  );

  const filtrados = filtro === "todos" ? pedidos : pedidos.filter((p) => p.status === filtro);

  return (
    <>
      <h1 className="admin-title">Pedidos</h1>

      <div className="chips">
        {statusDisponiveis.map((s) => (
          <button
            key={s}
            className={`chip ${filtro === s ? "chip-active" : ""}`}
            onClick={() => setFiltro(s)}
          >
            {s === "todos" ? "Todos" : ORDER_STATUS_LABEL[s] ?? s}
          </button>
        ))}
      </div>

      <table className="admin-table">
        <thead>
          <tr>
            <th>Pedido</th>
            <th>Data</th>
            <th>Pagamento</th>
            <th>Status</th>
            <th>Total</th>
          </tr>
        </thead>
        <tbody>
          {filtrados.map((p) => (
            <tr key={p.id}>
              <td>
                <Link to={`/pedido/${p.id}`}>#{p.id}</Link>
              </td>
              <td>{new Date(p.created_at).toLocaleDateString("pt-BR")}</td>
              <td>{METODO_LABEL[p.metodo_pagamento]}</td>
              <td>
                <span className={`stock-badge ${STATUS_CLASS[p.status]}`}>
                  {ORDER_STATUS_LABEL[p.status]}
                </span>
              </td>
              <td>{formatBRL(p.total_centavos)}</td>
            </tr>
          ))}
          {filtrados.length === 0 && (
            <tr>
              <td colSpan={5} className="empty">
                Nenhum pedido.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </>
  );
}
