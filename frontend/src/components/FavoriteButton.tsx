import { useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import { useFavorites } from "../contexts/FavoritesContext";

interface FavoriteButtonProps {
  produtoId: number;
}

export default function FavoriteButton({ produtoId }: FavoriteButtonProps) {
  const { user } = useAuth();
  const { favoriteIds, toggle } = useFavorites();
  const navigate = useNavigate();
  const active = favoriteIds.has(produtoId);

  const handleClick = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (!user) {
      navigate("/login");
      return;
    }
    toggle(produtoId).catch(() => undefined);
  };

  return (
    <button
      className={`fav-btn ${active ? "fav-active" : ""}`}
      onClick={handleClick}
      aria-label={active ? "Remover dos favoritos" : "Adicionar aos favoritos"}
      title={active ? "Remover dos favoritos" : "Adicionar aos favoritos"}
    >
      {active ? "♥" : "♡"}
    </button>
  );
}
