import { useEffect, useState } from "react";
import Logo from "./components/Logo";
import { getHealth, type HealthResponse } from "./services/api";

export default function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getHealth()
      .then(setHealth)
      .catch(() => setError("API indisponível"));
  }, []);

  return (
    <main className="container">
      <Logo size={200} />
      <h1 className="sr-only">Malta</h1>
      <p className="tagline">E-commerce Omnichannel</p>

      <section className="status">
        <h2>Status do sistema</h2>
        {error && <p className="error">{error}</p>}
        {!error && !health && <p>Verificando...</p>}
        {health && (
          <ul>
            <li>
              <span>API</span>
              <strong className={health.status === "ok" ? "ok" : "warn"}>{health.status}</strong>
            </li>
            <li>
              <span>Banco de dados</span>
              <strong className={health.database === "ok" ? "ok" : "warn"}>{health.database}</strong>
            </li>
          </ul>
        )}
      </section>
    </main>
  );
}
