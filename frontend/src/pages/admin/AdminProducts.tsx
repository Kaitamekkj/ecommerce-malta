import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { adminApi } from "../../services/admin";
import { formatBRL } from "../../utils/money";
import type { ProductListItem } from "../../types/catalog";

export default function AdminProducts() {
  const [produtos, setProdutos] = useState<ProductListItem[]>([]);
  const [busca, setBusca] = useState("");

  const load = (q?: string) =>
    adminApi.listProdutos(q).then((r) => setProdutos(r.items)).catch(() => undefined);

  useEffect(() => {
    load();
  }, []);

  return (
    <>
      <div className="admin-title-row">
        <h1 className="admin-title">Produtos</h1>
        <Link to="/admin/produtos/novo" className="btn-primary inline-btn">
          Novo produto
        </Link>
      </div>

      <form
        className="inline-form admin-search"
        onSubmit={(e) => {
          e.preventDefault();
          load(busca.trim() || undefined);
        }}
      >
        <input placeholder="Buscar..." value={busca} onChange={(e) => setBusca(e.target.value)} />
        <button className="btn-secondary" type="submit">
          Buscar
        </button>
      </form>

      <table className="admin-table">
        <thead>
          <tr>
            <th>Produto</th>
            <th>Categoria</th>
            <th>Menor preço</th>
            <th>Ações</th>
          </tr>
        </thead>
        <tbody>
          {produtos.map((p) => (
            <tr key={p.id}>
              <td>{p.nome}</td>
              <td>{p.categoria.nome}</td>
              <td>
                {p.preco_vigente_centavos != null ? formatBRL(p.preco_vigente_centavos) : "—"}
              </td>
              <td>
                <Link to={`/admin/produtos/${p.id}`}>Gerenciar</Link>
              </td>
            </tr>
          ))}
          {produtos.length === 0 && (
            <tr>
              <td colSpan={4} className="empty">
                Nenhum produto.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </>
  );
}
