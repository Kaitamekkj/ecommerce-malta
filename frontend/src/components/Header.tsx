import { Link } from "react-router-dom";
import Logo from "./Logo";
import { useAuth } from "../contexts/AuthContext";

export default function Header() {
  const { user } = useAuth();

  return (
    <header className="header">
      <Link to="/" className="header-brand">
        <Logo size={48} />
        <span className="header-title">Malta</span>
      </Link>
      <nav className="header-nav">
        {user ? (
          <Link to="/conta">Minha conta</Link>
        ) : (
          <Link to="/login">Entrar</Link>
        )}
      </nav>
    </header>
  );
}
