import { Link } from "react-router-dom";
import FavoriteButton from "./FavoriteButton";
import { formatBRL } from "../utils/money";
import type { ProductListItem } from "../types/catalog";

export default function ProductCard({ product }: { product: ProductListItem }) {
  return (
    <Link to={`/produto/${product.slug}`} className="product-card">
      <div className="product-card-image">
        {product.imagem ? (
          <img src={product.imagem} alt={product.nome} loading="lazy" />
        ) : (
          <span className="product-card-placeholder">Malta</span>
        )}
        {product.em_promocao && <span className="promo-badge">Promoção</span>}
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
      </div>
    </Link>
  );
}
