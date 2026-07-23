import { useEffect, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import Header from "../components/Header";
import { useCart } from "../contexts/CartContext";
import { ApiError } from "../services/api";
import { contaApi } from "../services/customer";
import { orderApi } from "../services/order";
import { formatBRL } from "../utils/money";
import type { Address } from "../types/customer";
import type { CardData, MetodoPagamento } from "../types/order";

export default function Checkout() {
  const { cart, refresh } = useCart();
  const navigate = useNavigate();
  const [enderecos, setEnderecos] = useState<Address[]>([]);
  const [enderecoId, setEnderecoId] = useState<number | null>(null);
  const [metodo, setMetodo] = useState<MetodoPagamento>("pix");
  const [card, setCard] = useState<CardData>({ numero: "", nome: "", validade: "", cvv: "" });
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    contaApi.listEnderecos().then((list) => {
      setEnderecos(list);
      setEnderecoId(list.find((e) => e.padrao)?.id ?? list[0]?.id ?? null);
    });
  }, []);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    if (!enderecoId) {
      setError("Cadastre um endereço de entrega antes de continuar.");
      return;
    }
    setError(null);
    setSubmitting(true);
    try {
      const order = await orderApi.checkout(
        enderecoId,
        metodo,
        metodo === "cartao" ? card : undefined
      );
      await refresh();
      navigate(`/pedido/${order.id}`);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Erro ao finalizar o pedido");
    } finally {
      setSubmitting(false);
    }
  };

  if (!cart) return null;
  if (cart.itens.length === 0) {
    return (
      <>
        <Header />
        <main className="page">
          <p className="empty">Seu carrinho está vazio.</p>
        </main>
      </>
    );
  }

  const setCardField = (k: keyof CardData, v: string) => setCard((c) => ({ ...c, [k]: v }));

  return (
    <>
      <Header />
      <main className="page cart-layout">
        <form className="checkout-form" onSubmit={submit}>
          <h1 className="page-title">Finalizar compra</h1>
          {error && <p className="form-error">{error}</p>}

          <section className="checkout-block">
            <h2>Endereço de entrega</h2>
            {enderecos.length === 0 ? (
              <p className="empty">
                Nenhum endereço.{" "}
                <a href="/conta" onClick={(e) => { e.preventDefault(); navigate("/conta"); }}>
                  Cadastrar
                </a>
              </p>
            ) : (
              <div className="radio-list">
                {enderecos.map((e) => (
                  <label key={e.id} className={`radio-card ${enderecoId === e.id ? "selected" : ""}`}>
                    <input
                      type="radio"
                      name="endereco"
                      checked={enderecoId === e.id}
                      onChange={() => setEnderecoId(e.id)}
                    />
                    <span>
                      <strong>{e.apelido}</strong> — {e.logradouro}, {e.numero}, {e.cidade}/{e.uf}
                    </span>
                  </label>
                ))}
              </div>
            )}
          </section>

          <section className="checkout-block">
            <h2>Forma de pagamento</h2>
            <div className="radio-list">
              {(["pix", "cartao", "boleto"] as MetodoPagamento[]).map((m) => (
                <label key={m} className={`radio-card ${metodo === m ? "selected" : ""}`}>
                  <input
                    type="radio"
                    name="metodo"
                    checked={metodo === m}
                    onChange={() => setMetodo(m)}
                  />
                  <span>{m === "pix" ? "PIX" : m === "cartao" ? "Cartão de crédito" : "Boleto"}</span>
                </label>
              ))}
            </div>

            {metodo === "cartao" && (
              <div className="card-fields">
                <label className="field">
                  Número do cartão
                  <input
                    value={card.numero}
                    onChange={(e) => setCardField("numero", e.target.value)}
                    placeholder="0000 0000 0000 0000"
                    required
                  />
                </label>
                <label className="field">
                  Nome impresso
                  <input
                    value={card.nome}
                    onChange={(e) => setCardField("nome", e.target.value)}
                    required
                  />
                </label>
                <div className="field-row">
                  <label className="field">
                    Validade
                    <input
                      value={card.validade}
                      onChange={(e) => setCardField("validade", e.target.value)}
                      placeholder="MM/AA"
                      required
                    />
                  </label>
                  <label className="field">
                    CVV
                    <input
                      value={card.cvv}
                      onChange={(e) => setCardField("cvv", e.target.value)}
                      placeholder="123"
                      required
                    />
                  </label>
                </div>
                <p className="sku-note">
                  Ambiente de teste: cartão terminado em dígito par é aprovado, ímpar é recusado.
                </p>
              </div>
            )}
          </section>

          <button className="btn-primary btn-block" type="submit" disabled={submitting}>
            {submitting ? "Processando..." : "Confirmar pedido"}
          </button>
        </form>

        <aside className="cart-summary">
          <h2>Resumo</h2>
          <dl className="summary-lines">
            <div>
              <dt>Subtotal</dt>
              <dd>{formatBRL(cart.subtotal_centavos)}</dd>
            </div>
            {cart.desconto_centavos > 0 && (
              <div className="discount">
                <dt>Desconto</dt>
                <dd>− {formatBRL(cart.desconto_centavos)}</dd>
              </div>
            )}
            <div>
              <dt>Frete</dt>
              <dd>{cart.frete_centavos === 0 ? "Grátis" : formatBRL(cart.frete_centavos)}</dd>
            </div>
            <div className="summary-total">
              <dt>Total</dt>
              <dd>{formatBRL(cart.total_centavos)}</dd>
            </div>
          </dl>
        </aside>
      </main>
    </>
  );
}
