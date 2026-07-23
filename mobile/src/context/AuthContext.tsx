import React, { createContext, useContext, useEffect, useState } from "react";
import { authApi, tokens, User } from "../api";

interface AuthValue {
  user: User | null;
  loading: boolean;
  login: (email: string, senha: string) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      if (await tokens.getRefresh()) {
        try {
          setUser(await authApi.me());
        } catch {
          await tokens.clear();
        }
      }
      setLoading(false);
    })();
  }, []);

  const login = async (email: string, senha: string) => {
    setUser(await authApi.login(email, senha));
  };
  const logout = async () => {
    await authApi.logout();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, logout }}>{children}</AuthContext.Provider>
  );
}

export function useAuth(): AuthValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth fora do provider");
  return ctx;
}
