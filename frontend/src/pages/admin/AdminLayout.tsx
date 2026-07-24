import { NavLink, Outlet } from "react-router-dom";
import Logo from "../../components/Logo";
import { useAuth } from "../../contexts/AuthContext";

const LINKS = [
  { to: "/admin", label: "Dashboard", end: true },
  { to: "/admin/pedidos", label: "Pedidos" },
  { to: "/admin/produtos", label: "Produtos" },
  { to: "/admin/categorias", label: "Categorias" },
  { to: "/admin/estoque", label: "Estoque" },
  { to: "/admin/dropshipping", label: "Dropshipping" },
  { to: "/admin/cupons", label: "Cupons" },
  { to: "/admin/fornecedores", label: "Fornecedores" },
];

export default function AdminLayout() {
  const { user } = useAuth();

  return (
    <div className="admin-shell">
      <aside className="admin-sidebar">
        <NavLink to="/" className="admin-brand">
          <Logo size={40} />
          <span>Malta Admin</span>
        </NavLink>
        <nav>
          {LINKS.map((l) => (
            <NavLink
              key={l.to}
              to={l.to}
              end={l.end}
              className={({ isActive }) => (isActive ? "admin-link active" : "admin-link")}
            >
              {l.label}
            </NavLink>
          ))}
        </nav>
        <div className="admin-user">
          <span>{user?.nome}</span>
          <NavLink to="/">← Voltar à loja</NavLink>
        </div>
      </aside>
      <main className="admin-content">
        <Outlet />
      </main>
    </div>
  );
}
