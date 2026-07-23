import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import Cart from "../pages/Cart";
import Catalog from "../pages/Catalog";
import Checkout from "../pages/Checkout";
import Dashboard from "../pages/Dashboard";
import Login from "../pages/Login";
import OrderDetail from "../pages/OrderDetail";
import ProductDetail from "../pages/ProductDetail";
import Register from "../pages/Register";
import type { ReactNode } from "react";

function Protected({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return <main className="container">Carregando...</main>;
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

function AnonymousOnly({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return <main className="container">Carregando...</main>;
  if (user) return <Navigate to="/" replace />;
  return <>{children}</>;
}

export default function AppRoutes() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Catalog />} />
        <Route path="/produto/:slug" element={<ProductDetail />} />
        <Route
          path="/carrinho"
          element={
            <Protected>
              <Cart />
            </Protected>
          }
        />
        <Route
          path="/checkout"
          element={
            <Protected>
              <Checkout />
            </Protected>
          }
        />
        <Route
          path="/pedido/:id"
          element={
            <Protected>
              <OrderDetail />
            </Protected>
          }
        />
        <Route
          path="/conta"
          element={
            <Protected>
              <Dashboard />
            </Protected>
          }
        />
        <Route
          path="/login"
          element={
            <AnonymousOnly>
              <Login />
            </AnonymousOnly>
          }
        />
        <Route
          path="/cadastro"
          element={
            <AnonymousOnly>
              <Register />
            </AnonymousOnly>
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
