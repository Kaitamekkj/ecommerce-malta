import { useState, type FormEvent } from "react";
import { useAuth } from "../../contexts/AuthContext";
import { ApiError } from "../../services/api";
import { contaApi } from "../../services/customer";

export default function PerfilTab() {
  const { user, logout } = useAuth();
  const [nome, setNome] = useState(user?.nome ?? "");
  const [telefone, setTelefone] = useState(user?.telefone ?? "");
  const [senhaAtual, setSenhaAtual] = useState("");
  const [senhaNova, setSenhaNova] = useState("");
  const [msg, setMsg] = useState<{ text: string; ok: boolean } | null>(null);

  const savePerfil = async (e: FormEvent) => {
    e.preventDefault();
    setMsg(null);
    try {
      await contaApi.updatePerfil({ nome, telefone: telefone || undefined });
      setMsg({ text: "Perfil atualizado", ok: true });
    } catch (err) {
      setMsg({
        text: err instanceof ApiError ? err.message : "Erro ao salvar",
        ok: false,
      });
    }
  };

  const saveSenha = async (e: FormEvent) => {
    e.preventDefault();
    setMsg(null);
    try {
      await contaApi.changeSenha(senhaAtual, senhaNova);
      setSenhaAtual("");
      setSenhaNova("");
      setMsg({ text: "Senha alterada", ok: true });
    } catch (err) {
      setMsg({
        text: err instanceof ApiError ? err.message : "Erro ao alterar senha",
        ok: false,
      });
    }
  };

  return (
    <div className="tab-panel">
      {msg && <p className={msg.ok ? "form-success" : "form-error"}>{msg.text}</p>}

      <form className="stack" onSubmit={savePerfil}>
        <h3>Dados pessoais</h3>
        <label className="field">
          Nome
          <input value={nome} onChange={(e) => setNome(e.target.value)} required minLength={2} />
        </label>
        <label className="field">
          Telefone
          <input type="tel" value={telefone} onChange={(e) => setTelefone(e.target.value)} />
        </label>
        <label className="field">
          E-mail
          <input value={user?.email ?? ""} disabled />
        </label>
        <button className="btn-primary" type="submit">
          Salvar
        </button>
      </form>

      <form className="stack" onSubmit={saveSenha}>
        <h3>Alterar senha</h3>
        <label className="field">
          Senha atual
          <input
            type="password"
            value={senhaAtual}
            onChange={(e) => setSenhaAtual(e.target.value)}
            required
          />
        </label>
        <label className="field">
          Nova senha
          <input
            type="password"
            value={senhaNova}
            onChange={(e) => setSenhaNova(e.target.value)}
            required
            minLength={8}
          />
        </label>
        <button className="btn-primary" type="submit">
          Alterar senha
        </button>
      </form>

      <button className="btn-secondary" onClick={logout}>
        Sair da conta
      </button>
    </div>
  );
}
