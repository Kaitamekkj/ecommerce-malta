import { useEffect, useState } from "react";
import Logo from "../components/Logo";
import { useAuth } from "../contexts/AuthContext";
import { getHealth, type HealthResponse } from "../services/api";

const TIPO_LABEL: Record<string, string> = {
  admin: "Administrador",
  cliente: "Cliente",
  funcionario: "Funcionário",
};

export default function Dashboard() {
  const { user, logout } = useAuth();
  const [health, setHealth] = useState<HealthResponse | null>(null);

  useEffect(() => {
    getHealth().then(setHealth).catch(() => setHealth(null));
  }, []);

  if (!user) return null;

  return (
    <main className="container">
      <Logo size={150} />
      <p className="tagline">E-commerce Omnichannel</p>

      <section className="status">
        <h2>Bem-vindo, {user.nome}</h2>
        <ul>
          <li>
            <span>E-mail</span>
            <strong>{user.email}</strong>
          </li>
          <li>
            <span>Perfil</span>
            <strong className="badge">{TIPO_LABEL[user.tipo] ?? user.tipo}</strong>
          </li>
          {health && (
            <li>
              <span>Sistema</span>
              <strong className={health.status === "ok" ? "ok" : "warn"}>
                {health.status === "ok" ? "operacional" : "degradado"}
              </strong>
            </li>
          )}
        </ul>
        <button className="btn-secondary" onClick={logout}>
          Sair
        </button>
      </section>
    </main>
  );
}
