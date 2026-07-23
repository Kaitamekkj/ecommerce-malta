import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { adminApi, type DashboardData } from "../../services/admin";
import { ORDER_STATUS_LABEL } from "../../services/order";
import { formatBRL } from "../../utils/money";

export default function AdminDashboard() {
  const [data, setData] = useState<DashboardData | null>(null);

  useEffect(() => {
    adminApi.dashboard().then(setData).catch(() => undefined);
  }, []);

  if (!data) return <p className="empty">Carregando...</p>;

  return (
    <>
      <h1 className="admin-title">Dashboard</h1>

      <div className="metric-grid">
        <div className="metric-card">
          <span>Receita</span>
          <strong>{formatBRL(data.receita_centavos)}</strong>
        </div>
        <div className="metric-card">
          <span>Pedidos</span>
          <strong>{data.total_pedidos}</strong>
        </div>
        <div className="metric-card">
          <span>Produtos ativos</span>
          <strong>
            {data.produtos_ativos}
            <small> / {data.total_produtos}</small>
          </strong>
        </div>
        <div className={`metric-card ${data.alertas_estoque > 0 ? "alert" : ""}`}>
          <span>Alertas de estoque</span>
          <strong>{data.alertas_estoque}</strong>
        </div>
      </div>

      <div className="admin-columns">
        <section className="admin-panel">
          <h2>Pedidos por status</h2>
          <ul className="status-list">
            {Object.entries(data.pedidos_por_status)
              .filter(([, n]) => n > 0)
              .map(([status, n]) => (
                <li key={status}>
                  <span>{ORDER_STATUS_LABEL[status] ?? status}</span>
                  <strong>{n}</strong>
                </li>
              ))}
            {data.total_pedidos === 0 && <li className="empty">Nenhum pedido ainda.</li>}
          </ul>
        </section>

        <section className="admin-panel">
          <h2>Pedidos recentes</h2>
          <ul className="status-list">
            {data.pedidos_recentes.map((p) => (
              <li key={p.id}>
                <Link to={`/pedido/${p.id}`}>Pedido #{p.id}</Link>
                <span className="status-mini">{ORDER_STATUS_LABEL[p.status] ?? p.status}</span>
                <strong>{formatBRL(p.total_centavos)}</strong>
              </li>
            ))}
            {data.pedidos_recentes.length === 0 && <li className="empty">Sem pedidos.</li>}
          </ul>
        </section>
      </div>
    </>
  );
}
