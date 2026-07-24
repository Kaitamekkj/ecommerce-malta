import { Link } from "react-router-dom";
import FavoriteButton from "./FavoriteButton";
import { formatBRL } from "../utils/money";
import type { ProductListItem } from "../types/catalog";

export default function ProductCard({ product }: { product: ProductListItem }) {
  const desconto =
    product.em_promocao && product.preco_centavos && product.preco_vigente_centavos
      ? Math.round((1 - product.preco_vigente_centavos / product.preco_centavos) * 100)
      : 0;

  return (
    <Link to={`/produto/${product.slug}`} className="product-card">
      <div className="product-card-image">
        {product.imagem ? (
          <img src={product.imagem} alt={product.nome} loading="lazy" />
        ) : (
          <span className="product-card-placeholder">Malta</span>
        )}
        {desconto > 0 && <span className="promo-badge">−{desconto}%</span>}
        <FavoriteButton produtoId={product.id} />
      </div>
      <div className="product-card-body">
        {product.marca && <span className="product-card-brand">{product.marca.nome}</span>}
        <h3>{product.nome}</h3>
        {product.preco_vigente_centavos != null && (
          <p className="product-card-price">
            {product.em_promocao && product.preco_centavos != null && (
              <s>{formatBRL(product.preco_centavos)}</s>
            )}
            <strong>{formatBRL(product.preco_vigente_centavos)}</strong>
          </p>
        )}
        <span className="product-card-cta">Ver produto</span>
      </div>
    </Link>
  );
}
