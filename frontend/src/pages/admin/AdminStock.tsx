import { useEffect, useState } from "react";
import { adminApi, type StockItem } from "../../services/admin";

export default function AdminStock() {
  const [alertas, setAlertas] = useState<StockItem[] | null>(null);

  useEffect(() => {
    adminApi.alertas().then(setAlertas).catch(() => setAlertas([]));
  }, []);

  return (
    <>
      <h1 className="admin-title">Estoque — alertas</h1>
      <p className="sku-note">
        Itens cujo disponível está no nível mínimo ou abaixo. A gestão detalhada por produto fica
        na tela de cada produto.
      </p>

      {alertas === null ? (
        <p className="empty">Carregando...</p>
      ) : alertas.length === 0 ? (
        <p className="form-success">Nenhum alerta — todos os itens acima do mínimo.</p>
      ) : (
        <table className="admin-table">
          <thead>
            <tr>
              <th>Variante</th>
              <th>Origem</th>
              <th>Disponível</th>
              <th>Mínimo</th>
            </tr>
          </thead>
          <tbody>
            {alertas.map((i) => (
              <tr key={i.id}>
                <td>#{i.variante_id}</td>
                <td>{i.origem}</td>
                <td className="warn">{i.disponivel}</td>
                <td>{i.estoque_minimo}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </>
  );
}
