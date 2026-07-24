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
import AdminCategories from "../pages/admin/AdminCategories";
import AdminCoupons from "../pages/admin/AdminCoupons";
import AdminDashboard from "../pages/admin/AdminDashboard";
import AdminDropshipping from "../pages/admin/AdminDropshipping";
import AdminLayout from "../pages/admin/AdminLayout";
import AdminOrders from "../pages/admin/AdminOrders";
import AdminProductDetail from "../pages/admin/AdminProductDetail";
import AdminProductForm from "../pages/admin/AdminProductForm";
import AdminProducts from "../pages/admin/AdminProducts";
import AdminStock from "../pages/admin/AdminStock";
import AdminSuppliers from "../pages/admin/AdminSuppliers";
import type { ReactNode } from "react";

function Protected({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return <main className="container">Carregando...</main>;
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

function StaffOnly({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return <main className="container">Carregando...</main>;
  if (!user) return <Navigate to="/login" replace />;
  if (user.tipo !== "admin" && user.tipo !== "funcionario") return <Navigate to="/" replace />;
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
        <Route
          path="/admin"
          element={
            <StaffOnly>
              <AdminLayout />
            </StaffOnly>
          }
        >
          <Route index element={<AdminDashboard />} />
          <Route path="pedidos" element={<AdminOrders />} />
          <Route path="produtos" element={<AdminProducts />} />
          <Route path="produtos/novo" element={<AdminProductForm />} />
          <Route path="produtos/:id" element={<AdminProductDetail />} />
          <Route path="categorias" element={<AdminCategories />} />
          <Route path="estoque" element={<AdminStock />} />
          <Route path="dropshipping" element={<AdminDropshipping />} />
          <Route path="cupons" element={<AdminCoupons />} />
          <Route path="fornecedores" element={<AdminSuppliers />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
