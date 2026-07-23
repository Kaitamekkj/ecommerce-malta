import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import FavoriteButton from "../components/FavoriteButton";
import Header from "../components/Header";
import StockBadge from "../components/StockBadge";
import { catalogApi } from "../services/catalog";
import { formatBRL } from "../utils/money";
import type { Product, Variant } from "../types/catalog";

function variantLabel(v: Variant): string {
  const valores = Object.values(v.atributos);
  return valores.length ? valores.join(" / ") : v.sku;
}

export default function ProductDetail() {
  const { slug } = useParams<{ slug: string }>();
  const [product, setProduct] = useState<Product | null>(null);
  const [notFound, setNotFound] = useState(false);
  const [selected, setSelected] = useState<Variant | null>(null);
  const [disponivel, setDisponivel] = useState<number | null>(null);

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
              disabled
              title={
                disponivel === 0
                  ? "Produto esgotado"
                  : "Disponível na fase Carrinho (M6)"
              }
            >
              {disponivel === 0 ? "Esgotado" : "Adicionar ao carrinho"}
            </button>
            <p className="sku-note">SKU: {selected?.sku}</p>
          </div>
        </div>
      </main>
    </>
  );
}
