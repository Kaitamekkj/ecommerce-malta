import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { useAuth } from "./AuthContext";
import { contaApi } from "../services/customer";

interface FavoritesContextValue {
  favoriteIds: Set<number>;
  toggle: (produtoId: number) => Promise<void>;
}

const FavoritesContext = createContext<FavoritesContextValue | null>(null);

export function FavoritesProvider({ children }: { children: ReactNode }) {
  const { user } = useAuth();
  const [favoriteIds, setFavoriteIds] = useState<Set<number>>(new Set());

  useEffect(() => {
    if (!user) {
      setFavoriteIds(new Set());
      return;
    }
    contaApi
      .listFavoritoIds()
      .then((ids) => setFavoriteIds(new Set(ids)))
      .catch(() => undefined);
  }, [user]);

  const toggle = async (produtoId: number) => {
    const { favoritado } = await contaApi.toggleFavorito(produtoId);
    setFavoriteIds((prev) => {
      const next = new Set(prev);
      if (favoritado) next.add(produtoId);
      else next.delete(produtoId);
      return next;
    });
  };

  return (
    <FavoritesContext.Provider value={{ favoriteIds, toggle }}>
      {children}
    </FavoritesContext.Provider>
  );
}

export function useFavorites(): FavoritesContextValue {
  const ctx = useContext(FavoritesContext);
  if (!ctx) throw new Error("useFavorites deve ser usado dentro de FavoritesProvider");
  return ctx;
}
