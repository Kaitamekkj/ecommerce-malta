import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import Logo from "../components/Logo";
import { useAuth } from "../contexts/AuthContext";
import { ApiError } from "../services/api";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [nome, setNome] = useState("");
  const [email, setEmail] = useState("");
  const [telefone, setTelefone] = useState("");
  const [senha, setSenha] = useState("");
  const [confirmar, setConfirmar] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    if (senha !== confirmar) {
      setError("As senhas não conferem");
      return;
    }
    setSubmitting(true);
    try {
      await register({ nome, email, senha, telefone: telefone || undefined });
      navigate("/");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Erro ao cadastrar, tente novamente");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <main className="container">
      <Logo size={150} />
      <p className="tagline">E-commerce Omnichannel</p>

      <form className="auth-card" onSubmit={handleSubmit}>
        <h2>Criar conta</h2>
        {error && <p className="form-error">{error}</p>}
        <label className="field">
          Nome
          <input value={nome} onChange={(e) => setNome(e.target.value)} required minLength={2} autoFocus />
        </label>
        <label className="field">
          E-mail
          <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        </label>
        <label className="field">
          Telefone <span className="optional">(opcional)</span>
          <input type="tel" value={telefone} onChange={(e) => setTelefone(e.target.value)} />
        </label>
        <label className="field">
          Senha
          <input
            type="password"
            value={senha}
            onChange={(e) => setSenha(e.target.value)}
            required
            minLength={8}
          />
        </label>
        <label className="field">
          Confirmar senha
          <input
            type="password"
            value={confirmar}
            onChange={(e) => setConfirmar(e.target.value)}
            required
          />
        </label>
        <button className="btn-primary" type="submit" disabled={submitting}>
          {submitting ? "Criando conta..." : "Criar conta"}
        </button>
        <p className="auth-alt">
          Já tem conta? <Link to="/login">Entrar</Link>
        </p>
      </form>
    </main>
  );
}
