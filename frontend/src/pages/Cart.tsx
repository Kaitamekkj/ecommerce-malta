import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Header from "../components/Header";
import { useCart } from "../contexts/CartContext";
import { ApiError } from "../services/api";
import { cartApi } from "../services/cart";
import { formatBRL } from "../utils/money";
import type { Cart as CartType } from "../types/cart";

export default function Cart() {
  const { cart, setCart } = useCart();
  const navigate = useNavigate();
  const [cupom, setCupom] = useState("");
  const [cep, setCep] = useState("");
  const [msg, setMsg] = useState<string | null>(null);

  if (!cart) return null;

  const run = async (fn: () => Promise<CartType>) => {
    setMsg(null);
    try {
      setCart(await fn());
    } catch (err) {
      setMsg(err instanceof ApiError ? err.message : "Erro na operação");
    }
  };

  if (cart.itens.length === 0) {
    return (
      <>
        <Header />
        <main className="page">
          <h1 className="page-title">Seu carrinho</h1>
          <p className="empty">Seu carrinho está vazio.</p>
          <Link to="/" className="btn-primary inline-btn">
            Ver produtos
          </Link>
        </main>
      </>
    );
  }

  return (
    <>
      <Header />
      <main className="page cart-layout">
        <section className="cart-items">
          <h1 className="page-title">Seu carrinho</h1>
          {msg && <p className="form-error">{msg}</p>}

          {cart.itens.map((item) => (
            <div key={item.variante_id} className={`cart-item ${item.indisponivel ? "unavailable" : ""}`}>
              <div className="cart-item-image">
                {item.imagem ? (
                  <img src={item.imagem} alt={item.produto_nome} />
                ) : (
                  <span className="product-card-placeholder">Malta</span>
                )}
              </div>
              <div className="cart-item-info">
                <Link to={`/produto/${item.produto_slug}`}>{item.produto_nome}</Link>
                <span className="cart-item-variant">{item.variante_label}</span>
                {item.indisponivel && (
                  <span className="stock-badge stock-out">Estoque insuficiente</span>
                )}
              </div>
              <div className="cart-item-qty">
                <button
                  onClick={() =>
                    run(() =>
                      item.quantidade <= 1
                        ? cartApi.removeItem(item.variante_id)
                        : cartApi.updateItem(item.variante_id, item.quantidade - 1)
                    )
                  }
                >
                  −
                </button>
                <span>{item.quantidade}</span>
                <button
                  disabled={item.quantidade >= item.disponivel}
                  onClick={() => run(() => cartApi.updateItem(item.variante_id, item.quantidade + 1))}
                >
                  +
                </button>
              </div>
              <div className="cart-item-price">{formatBRL(item.subtotal_centavos)}</div>
              <button
                className="cart-item-remove"
                aria-label="Remover"
                onClick={() => run(() => cartApi.removeItem(item.variante_id))}
              >
                ✕
              </button>
            </div>
          ))}
        </section>

        <aside className="cart-summary">
          <h2>Resumo</h2>

          <div className="coupon-row">
            {cart.cupom ? (
              <div className="coupon-applied">
                <span>
                  Cupom <strong>{cart.cupom.codigo}</strong>
                </span>
                <button onClick={() => run(() => cartApi.removeCoupon())}>Remover</button>
              </div>
            ) : (
              <form
                className="inline-form"
                onSubmit={(e) => {
                  e.preventDefault();
                  run(() => cartApi.applyCoupon(cupom.trim())).then(() => setCupom(""));
                }}
              >
                <input
                  placeholder="Cupom de desconto"
                  value={cupom}
                  onChange={(e) => setCupom(e.target.value.toUpperCase())}
                />
                <button className="btn-secondary" type="submit">
                  Aplicar
                </button>
              </form>
            )}
          </div>

          <form
            className="inline-form"
            onSubmit={(e) => {
              e.preventDefault();
              run(() => cartApi.setShipping(cep.replace(/\D/g, "")));
            }}
          >
            <input
              placeholder="CEP para frete"
              value={cep}
              onChange={(e) => setCep(e.target.value)}
            />
            <button className="btn-secondary" type="submit">
              Calcular
            </button>
          </form>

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

          <button
            className="btn-primary btn-block"
            disabled={cart.tem_indisponivel}
            title={
              cart.tem_indisponivel ? "Remova itens sem estoque para continuar" : undefined
            }
            onClick={() => navigate("/checkout")}
          >
            Finalizar compra
          </button>
          {cart.tem_indisponivel && (
            <p className="sku-note">Há itens com estoque insuficiente no carrinho.</p>
          )}
        </aside>
      </main>
    </>
  );
}
