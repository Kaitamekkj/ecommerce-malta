import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import Header from "../components/Header";
import { ApiError } from "../services/api";
import { METODO_LABEL, ORDER_STATUS_LABEL, orderApi } from "../services/order";
import { formatBRL } from "../utils/money";
import type { Order } from "../types/order";

const STATUS_CLASS: Record<string, string> = {
  aguardando_pagamento: "stock-low",
  pago: "stock-ok",
  pagamento_recusado: "stock-out",
  cancelado: "stock-out",
};

export default function OrderDetail() {
  const { id } = useParams<{ id: string }>();
  const [order, setOrder] = useState<Order | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [working, setWorking] = useState(false);

  const load = () => {
    if (!id) return;
    orderApi
      .get(Number(id))
      .then(setOrder)
      .catch(() => setError("Pedido não encontrado"));
  };

  useEffect(load, [id]);

  const simular = async (aprovar: boolean) => {
    if (!order) return;
    setWorking(true);
    try {
      setOrder(await orderApi.simular(order.id, aprovar));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Erro");
    } finally {
      setWorking(false);
    }
  };

  if (error) {
    return (
      <>
        <Header />
        <main className="page">
          <p className="empty">{error}</p>
          <Link to="/" className="back-link">← Voltar à vitrine</Link>
        </main>
      </>
    );
  }
  if (!order) {
    return (
      <>
        <Header />
        <main className="page">Carregando...</main>
      </>
    );
  }

  const pag = order.pagamento;
  const pendente = order.status === "aguardando_pagamento";

  return (
    <>
      <Header />
      <main className="page order-detail">
        <div className="order-head">
          <h1 className="page-title">Pedido #{order.id}</h1>
          <span className={`stock-badge ${STATUS_CLASS[order.status]}`}>
            {ORDER_STATUS_LABEL[order.status]}
          </span>
        </div>

        {order.status === "pago" && (
          <p className="form-success">Pagamento confirmado! Seu pedido está sendo preparado.</p>
        )}
        {order.status === "pagamento_recusado" && (
          <p className="form-error">O pagamento foi recusado. Você pode tentar um novo pedido.</p>
        )}

        {pendente && pag && (
          <section className="payment-panel">
            <h2>Pagamento via {METODO_LABEL[pag.metodo]}</h2>

            {pag.metodo === "pix" && pag.pix_copia_cola && (
              <>
                <p>Escaneie o QR Code ou copie o código PIX:</p>
                <div className="pix-fake">
                  <div className="pix-qr">▢▣▢▣▢<br />▣▢▣▢▣<br />▢▣▢▣▢</div>
                  <code className="pix-code">{pag.pix_copia_cola}</code>
                </div>
              </>
            )}
            {pag.metodo === "boleto" && pag.boleto_linha_digitavel && (
              <>
                <p>Linha digitável do boleto:</p>
                <code className="pix-code">{pag.boleto_linha_digitavel}</code>
              </>
            )}

            <div className="simulate-box">
              <p className="sku-note">
                Ambiente de teste — simule o retorno do banco/PSP:
              </p>
              <div className="field-row">
                <button className="btn-primary" disabled={working} onClick={() => simular(true)}>
                  {working ? "..." : "Simular pagamento aprovado"}
                </button>
                <button className="btn-secondary" disabled={working} onClick={() => simular(false)}>
                  Simular recusa
                </button>
              </div>
            </div>
          </section>
        )}

        <section className="checkout-block">
          <h2>Itens</h2>
          <ul className="order-items">
            {order.itens.map((item, i) => (
              <li key={i}>
                <span>
                  {item.quantidade}× {item.produto_nome}
                  {item.variante_label ? ` (${item.variante_label})` : ""}
                </span>
                <strong>{formatBRL(item.subtotal_centavos)}</strong>
              </li>
            ))}
          </ul>
        </section>

        <section className="checkout-block">
          <h2>Entrega</h2>
          <p className="order-address">
            {order.endereco_logradouro}, {order.endereco_numero}
            {order.endereco_complemento ? ` — ${order.endereco_complemento}` : ""}
            <br />
            {order.endereco_bairro}, {order.endereco_cidade}/{order.endereco_uf} — CEP{" "}
            {order.endereco_cep}
          </p>
        </section>

        <aside className="cart-summary order-summary">
          <dl className="summary-lines">
            <div>
              <dt>Subtotal</dt>
              <dd>{formatBRL(order.subtotal_centavos)}</dd>
            </div>
            {order.desconto_centavos > 0 && (
              <div className="discount">
                <dt>Desconto{order.cupom_codigo ? ` (${order.cupom_codigo})` : ""}</dt>
                <dd>− {formatBRL(order.desconto_centavos)}</dd>
              </div>
            )}
            <div>
              <dt>Frete</dt>
              <dd>{order.frete_centavos === 0 ? "Grátis" : formatBRL(order.frete_centavos)}</dd>
            </div>
            <div className="summary-total">
              <dt>Total</dt>
              <dd>{formatBRL(order.total_centavos)}</dd>
            </div>
          </dl>
        </aside>
      </main>
    </>
  );
}
