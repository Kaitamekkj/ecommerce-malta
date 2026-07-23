import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import FavoriteButton from "../components/FavoriteButton";
import Header from "../components/Header";
import StockBadge from "../components/StockBadge";
import { useAuth } from "../contexts/AuthContext";
import { useCart } from "../contexts/CartContext";
import { ApiError } from "../services/api";
import { catalogApi } from "../services/catalog";
import { formatBRL } from "../utils/money";
import type { Product, Variant } from "../types/catalog";

function variantLabel(v: Variant): string {
  const valores = Object.values(v.atributos);
  return valores.length ? valores.join(" / ") : v.sku;
}

export default function ProductDetail() {
  const { slug } = useParams<{ slug: string }>();
  const { user } = useAuth();
  const { addItem } = useCart();
  const navigate = useNavigate();
  const [product, setProduct] = useState<Product | null>(null);
  const [notFound, setNotFound] = useState(false);
  const [selected, setSelected] = useState<Variant | null>(null);
  const [disponivel, setDisponivel] = useState<number | null>(null);
  const [addMsg, setAddMsg] = useState<string | null>(null);
  const [adding, setAdding] = useState(false);

  const handleAdd = async () => {
    if (!user) {
      navigate("/login");
      return;
    }
    if (!selected) return;
    setAddMsg(null);
    setAdding(true);
    try {
      await addItem(selected.id, 1);
      setAddMsg("Adicionado ao carrinho!");
    } catch (err) {
      setAddMsg(err instanceof ApiError ? err.message : "Erro ao adicionar");
    } finally {
      setAdding(false);
    }
  };

  useEffect(() => {
    if (!slug) return;
    catalogApi
      .getProduto(slug)
      .then((p) => {
        setProduct(p);
        setSelected(p.variantes.find((v) => v.ativo) ?? null);
      })
      .catch(() => setNotFound(true));
  }, [slug]);

  useEffect(() => {
    if (!selected) return;
    setDisponivel(null);
    catalogApi
      .getDisponibilidade(selected.id)
      .then((d) => setDisponivel(d.disponivel))
      .catch(() => setDisponivel(null));
  }, [selected]);

  if (notFound) {
    return (
      <>
        <Header />
        <main className="page">
          <p className="empty">Produto não encontrado.</p>
          <Link to="/" className="back-link">
            ← Voltar à vitrine
          </Link>
        </main>
      </>
    );
  }

  if (!product) {
    return (
      <>
        <Header />
        <main className="page">Carregando...</main>
      </>
    );
  }

  const variantesAtivas = product.variantes.filter((v) => v.ativo);

  return (
    <>
      <Header />
      <main className="page product-detail">
        <Link to="/" className="back-link">
          ← Voltar à vitrine
        </Link>
        <div className="product-detail-grid">
          <div className="product-detail-image">
            {product.imagens[0] ? (
              <img src={product.imagens[0].url} alt={product.imagens[0].alt ?? product.nome} />
            ) : (
              <span className="product-card-placeholder">Malta</span>
            )}
          </div>
          <div className="product-detail-info">
            <span className="product-card-brand">
              {product.marca?.nome ?? product.categoria.nome}
            </span>
            <div className="title-row">
              <h1>{product.nome}</h1>
              <FavoriteButton produtoId={product.id} />
            </div>
            {product.descricao && <p className="product-desc">{product.descricao}</p>}

            {variantesAtivas.length > 1 && (
              <div className="variant-picker">
                <span className="variant-label">Opções</span>
                <div className="chips">
                  {variantesAtivas.map((v) => (
                    <button
                      key={v.id}
                      className={`chip ${selected?.id === v.id ? "chip-active" : ""}`}
                      onClick={() => setSelected(v)}
                    >
                      {variantLabel(v)}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {selected && (
              <div className="price-block">
                {selected.em_promocao && (
                  <s className="price-old">{formatBRL(selected.preco_centavos)}</s>
                )}
                <span className="price-current">
                  {formatBRL(selected.preco_vigente_centavos)}
                </span>
                {selected.em_promocao && <span className="promo-badge">Promoção</span>}
              </div>
            )}

            <div className="stock-row">
              <StockBadge disponivel={disponivel} />
            </div>

            <button
              className="btn-primary btn-block"
              disabled={disponivel === 0 || adding}
              onClick={handleAdd}
            >
              {disponivel === 0 ? "Esgotado" : adding ? "Adicionando..." : "Adicionar ao carrinho"}
            </button>
            {addMsg && <p className="add-msg">{addMsg}</p>}
            <p className="sku-note">SKU: {selected?.sku}</p>
          </div>
        </div>
      </main>
    </>
  );
}
