import { useEffect, useState } from "react";
import { contaApi } from "../../services/customer";
import { formatBRL } from "../../utils/money";
import type { CashbackSummary } from "../../types/customer";

export default function CashbackTab() {
  const [data, setData] = useState<CashbackSummary | null>(null);

  useEffect(() => {
    contaApi.getCashback().then(setData).catch(() => undefined);
  }, []);

  if (!data) return <p className="empty">Carregando...</p>;

  return (
    <div className="tab-panel">
      <div className="cashback-balance">
        <span>Saldo disponível</span>
        <strong>{formatBRL(data.saldo_centavos)}</strong>
      </div>

      {data.lancamentos.length === 0 ? (
        <p className="empty">Nenhum lançamento ainda. Compras futuras gerarão cashback.</p>
      ) : (
        <ul className="cashback-list">
          {data.lancamentos.map((l) => (
            <li key={l.id}>
              <div>
                <span>{l.descricao}</span>
                <small>{new Date(l.created_at).toLocaleDateString("pt-BR")}</small>
              </div>
              <strong className={l.valor_centavos >= 0 ? "ok" : "error"}>
                {l.valor_centavos >= 0 ? "+" : ""}
                {formatBRL(l.valor_centavos)}
              </strong>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
