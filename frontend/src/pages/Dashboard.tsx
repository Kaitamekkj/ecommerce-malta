import { useState } from "react";
import Header from "../components/Header";
import { useAuth } from "../contexts/AuthContext";
import CashbackTab from "./conta/CashbackTab";
import EnderecosTab from "./conta/EnderecosTab";
import FavoritosTab from "./conta/FavoritosTab";
import PedidosTab from "./conta/PedidosTab";
import PerfilTab from "./conta/PerfilTab";

const TIPO_LABEL: Record<string, string> = {
  admin: "Administrador",
  cliente: "Cliente",
  funcionario: "Funcionário",
};

const TABS = [
  { id: "perfil", label: "Perfil" },
  { id: "pedidos", label: "Pedidos" },
  { id: "enderecos", label: "Endereços" },
  { id: "favoritos", label: "Favoritos" },
  { id: "cashback", label: "Cashback" },
] as const;

type TabId = (typeof TABS)[number]["id"];

export default function Dashboard() {
  const { user } = useAuth();
  const [tab, setTab] = useState<TabId>("perfil");

  if (!user) return null;

  return (
    <>
      <Header />
      <main className="page account-page">
        <div className="account-header">
          <h1>Minha conta</h1>
          <span className="badge">{TIPO_LABEL[user.tipo] ?? user.tipo}</span>
        </div>

        <div className="chips account-tabs">
          {TABS.map((t) => (
            <button
              key={t.id}
              className={`chip ${tab === t.id ? "chip-active" : ""}`}
              onClick={() => setTab(t.id)}
            >
              {t.label}
            </button>
          ))}
        </div>

        {tab === "perfil" && <PerfilTab />}
        {tab === "pedidos" && <PedidosTab />}
        {tab === "enderecos" && <EnderecosTab />}
        {tab === "favoritos" && <FavoritosTab />}
        {tab === "cashback" && <CashbackTab />}
      </main>
    </>
  );
}
