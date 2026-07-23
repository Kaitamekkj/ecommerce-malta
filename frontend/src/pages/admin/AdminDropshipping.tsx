import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { adminApi, type SupplierOrder } from "../../services/admin";
import { formatBRL } from "../../utils/money";

const STATUS_CLASS: Record<string, string> = {
  criado: "stock-low",
  confirmado: "stock-low",
  enviado: "stock-ok",
  entregue: "stock-ok",
  erro: "stock-out",
};

export default function AdminDropshipping() {
  const [pedidos, setPedidos] = useState<SupplierOrder[]>([]);
  const [msg, setMsg] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const load = () => adminApi.listSupplierOrders().then(setPedidos).catch(() => undefined);

  useEffect(() => {
    load();
  }, []);

  const sync = async (fn: () => Promise<{ mensagem: string }>) => {
    setBusy(true);
    setMsg(null);
    try {
      const r = await fn();
      setMsg(r.mensagem);
      await load();
    } catch {
      setMsg("Erro na sincronização");
    } finally {
      setBusy(false);
    }
  };

  return (
    <>
      <h1 className="admin-title">Dropshipping</h1>
      <p className="sku-note">
        Pedidos ao fornecedor são criados automaticamente quando um pedido com item dropship é pago.
        Use a sincronização para puxar estoque, preços e rastreamento do fornecedor.
      </p>

      <div className="field-row sync-actions">
        <button className="btn-primary" disabled={busy} onClick={() => sync(adminApi.syncEstoque)}>
          Sincronizar estoque
        </button>
        <button className="btn-secondary" disabled={busy} onClick={() => sync(adminApi.syncPrecos)}>
          Sincronizar preços
        </button>
        <button className="btn-secondary" disabled={busy} onClick={() => sync(adminApi.syncRastreio)}>
          Sincronizar rastreio
        </button>
      </div>
      {msg && <p className="form-success">{msg}</p>}

      <h2 className="admin-subtitle">Pedidos ao fornecedor</h2>
      <table className="admin-table">
        <thead>
          <tr>
            <th>ID fornecedor</th>
            <th>Pedido</th>
            <th>Status</th>
            <th>Rastreio</th>
            <th>Custo</th>
          </tr>
        </thead>
        <tbody>
          {pedidos.map((p) => (
            <tr key={p.id}>
              <td>{p.external_id}</td>
              <td>
                <Link to={`/pedido/${p.pedido_id}`}>#{p.pedido_id}</Link>
              </td>
              <td>
                <span className={`stock-badge ${STATUS_CLASS[p.status]}`}>{p.status}</span>
              </td>
              <td>{p.codigo_rastreio ?? "—"}</td>
              <td>{formatBRL(p.custo_centavos)}</td>
            </tr>
          ))}
          {pedidos.length === 0 && (
            <tr>
              <td colSpan={5} className="empty">
                Nenhum pedido ao fornecedor ainda.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </>
  );
}
