import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import Header from "../components/Header";
import { useAuth } from "../contexts/AuthContext";
import { ApiError } from "../services/api";
import { METODO_LABEL, ORDER_STATUS_LABEL, orderApi } from "../services/order";
import { formatBRL } from "../utils/money";
import type { Order } from "../types/order";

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

export default function OrderDetail() {
  const { id } = useParams<{ id: string }>();
  const { user } = useAuth();
  const [order, setOrder] = useState<Order | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [working, setWorking] = useState(false);
  const [rastreio, setRastreio] = useState("");

  const isStaff = user?.tipo === "admin" || user?.tipo === "funcionario";

  const load = () => {
    if (!id) return;
    orderApi
      .get(Number(id))
      .then(setOrder)
      .catch(() => setError("Pedido não encontrado"));
  };

  useEffect(load, [id]);

  const run = async (fn: () => Promise<Order>) => {
    setError(null);
    setWorking(true);
    try {
      setOrder(await fn());
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Erro");
    } finally {
      setWorking(false);
    }
  };

  const simular = (aprovar: boolean) => order && run(() => orderApi.simular(order.id, aprovar));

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
  const podeCancelarCliente =
    !isStaff && (order.status === "pago" || order.status === "em_separacao");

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
        {error && <p className="form-error">{error}</p>}

        {order.eventos.length > 0 && (
          <section className="checkout-block">
            <h2>Acompanhamento</h2>
            <ol className="timeline">
              {order.eventos.map((ev, i) => (
                <li key={i} className={i === order.eventos.length - 1 ? "current" : ""}>
                  <span className="timeline-dot" />
                  <div>
                    <strong>{ORDER_STATUS_LABEL[ev.status]}</strong>
                    {ev.nota && <span className="timeline-note">{ev.nota}</span>}
                    <small>{new Date(ev.created_at).toLocaleString("pt-BR")}</small>
                  </div>
                </li>
              ))}
            </ol>
            {order.codigo_rastreio && (
              <p className="sku-note">
                Rastreio: <strong>{order.codigo_rastreio}</strong>
                {order.transportadora ? ` (${order.transportadora})` : ""}
              </p>
            )}
          </section>
        )}

        {podeCancelarCliente && (
          <button
            className="btn-secondary"
            disabled={working}
            onClick={() => run(() => orderApi.cancelar(order.id))}
          >
            Cancelar pedido
          </button>
        )}

        {isStaff && !["cancelado", "devolvido", "pagamento_recusado", "aguardando_pagamento"].includes(order.status) && (
          <section className="checkout-block staff-actions">
            <h2>Ações (equipe)</h2>
            <div className="field-row">
              {order.status === "pago" && (
                <button className="btn-primary" disabled={working} onClick={() => run(() => orderApi.separar(order.id))}>
                  Iniciar separação
                </button>
              )}
              {order.status === "em_separacao" && (
                <>
                  <input
                    className="rastreio-input"
                    placeholder="Código de rastreio"
                    value={rastreio}
                    onChange={(e) => setRastreio(e.target.value)}
                  />
                  <button
                    className="btn-primary"
                    disabled={working || rastreio.trim().length < 3}
                    onClick={() => run(() => orderApi.enviar(order.id, rastreio.trim(), "Correios"))}
                  >
                    Marcar como enviado
                  </button>
                </>
              )}
              {order.status === "enviado" && (
                <button className="btn-primary" disabled={working} onClick={() => run(() => orderApi.entregar(order.id))}>
                  Marcar como entregue
                </button>
              )}
              {order.status === "entregue" && (
                <button className="btn-secondary" disabled={working} onClick={() => run(() => orderApi.devolver(order.id, "Devolução"))}>
                  Registrar devolução
                </button>
              )}
              {(order.status === "pago" || order.status === "em_separacao") && (
                <button className="btn-secondary" disabled={working} onClick={() => run(() => orderApi.cancelar(order.id))}>
                  Cancelar
                </button>
              )}
            </div>
          </section>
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
