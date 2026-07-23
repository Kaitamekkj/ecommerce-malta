import { Link } from "react-router-dom";
import Logo from "./Logo";
import { useAuth } from "../contexts/AuthContext";
import { useCart } from "../contexts/CartContext";

export default function Header() {
  const { user } = useAuth();
  const { totalItens } = useCart();

  return (
    <header className="header">
      <Link to="/" className="header-brand">
        <Logo size={48} />
        <span className="header-title">Malta</span>
      </Link>
      <nav className="header-nav">
        {(user?.tipo === "admin" || user?.tipo === "funcionario") && (
          <Link to="/admin" className="admin-nav-link">
            Painel
          </Link>
        )}
        <Link to="/carrinho" className="cart-link">
          Carrinho
          {totalItens > 0 && <span className="cart-count">{totalItens}</span>}
        </Link>
        {user ? <Link to="/conta">Minha conta</Link> : <Link to="/login">Entrar</Link>}
      </nav>
    </header>
  );
}
