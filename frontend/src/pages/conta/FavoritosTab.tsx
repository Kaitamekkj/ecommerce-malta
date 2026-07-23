import { useEffect, useState } from "react";
import ProductCard from "../../components/ProductCard";
import { useFavorites } from "../../contexts/FavoritesContext";
import { contaApi } from "../../services/customer";
import type { FavoriteItem } from "../../types/customer";

export default function FavoritosTab() {
  const { favoriteIds } = useFavorites();
  const [items, setItems] = useState<FavoriteItem[] | null>(null);

  useEffect(() => {
    contaApi.listFavoritos().then(setItems).catch(() => setItems([]));
  }, [favoriteIds]);

  if (items === null) return <p className="empty">Carregando...</p>;
  if (items.length === 0) {
    return <p className="empty">Você ainda não favoritou nenhum produto.</p>;
  }

  return (
    <div className="product-grid">
      {items.map((f) => (
        <ProductCard key={f.produto.id} product={f.produto} />
      ))}
    </div>
  );
}
