import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { useAuth } from "./AuthContext";
import { cartApi } from "../services/cart";
import type { Cart } from "../types/cart";

interface CartContextValue {
  cart: Cart | null;
  totalItens: number;
  refresh: () => Promise<void>;
  addItem: (varianteId: number, quantidade?: number) => Promise<void>;
  setCart: (cart: Cart) => void;
}

const CartContext = createContext<CartContextValue | null>(null);

export function CartProvider({ children }: { children: ReactNode }) {
  const { user } = useAuth();
  const [cart, setCart] = useState<Cart | null>(null);

  const refresh = async () => {
    if (!user) {
      setCart(null);
      return;
    }
    try {
      setCart(await cartApi.get());
    } catch {
      setCart(null);
    }
  };

  useEffect(() => {
    refresh();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  const addItem = async (varianteId: number, quantidade = 1) => {
    const updated = await cartApi.addItem(varianteId, quantidade);
    setCart(updated);
  };

  return (
    <CartContext.Provider
      value={{ cart, totalItens: cart?.total_itens ?? 0, refresh, addItem, setCart }}
    >
      {children}
    </CartContext.Provider>
  );
}

export function useCart(): CartContextValue {
  const ctx = useContext(CartContext);
  if (!ctx) throw new Error("useCart deve ser usado dentro de CartProvider");
  return ctx;
}
