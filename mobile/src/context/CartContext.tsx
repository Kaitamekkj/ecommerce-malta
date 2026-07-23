import React, { createContext, useContext, useEffect, useState } from "react";
import { Cart, cartApi } from "../api";
import { useAuth } from "./AuthContext";

interface CartValue {
  cart: Cart | null;
  totalItens: number;
  refresh: () => Promise<void>;
  add: (varianteId: number) => Promise<void>;
  remove: (varianteId: number) => Promise<void>;
  setCart: (c: Cart) => void;
}

const CartContext = createContext<CartValue | null>(null);

export function CartProvider({ children }: { children: React.ReactNode }) {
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

  const add = async (varianteId: number) => setCart(await cartApi.add(varianteId, 1));
  const remove = async (varianteId: number) => setCart(await cartApi.remove(varianteId));

  return (
    <CartContext.Provider
      value={{ cart, totalItens: cart?.total_itens ?? 0, refresh, add, remove, setCart }}
    >
      {children}
    </CartContext.Provider>
  );
}

export function useCart(): CartValue {
  const ctx = useContext(CartContext);
  if (!ctx) throw new Error("useCart fora do provider");
  return ctx;
}
