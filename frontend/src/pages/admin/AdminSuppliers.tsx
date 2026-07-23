import { useEffect, useState, type FormEvent } from "react";
import { adminApi, type Supplier } from "../../services/admin";
import { ApiError } from "../../services/api";

export default function AdminSuppliers() {
  const [fornecedores, setFornecedores] = useState<Supplier[]>([]);
  const [nome, setNome] = useState("");
  const [email, setEmail] = useState("");
  const [prazo, setPrazo] = useState("");
  const [msg, setMsg] = useState<string | null>(null);

  const load = () => adminApi.listFornecedores().then(setFornecedores).catch(() => undefined);

  useEffect(() => {
    load();
  }, []);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setMsg(null);
    try {
      await adminApi.createFornecedor({
        nome,
        email: email || null,
        tempo_entrega_dias: prazo ? Number(prazo) : null,
        ativo: true,
      });
      setNome("");
      setEmail("");
      setPrazo("");
      await load();
      setMsg("Fornecedor criado");
    } catch (err) {
      setMsg(err instanceof ApiError ? err.message : "Erro ao criar fornecedor");
    }
  };

  return (
    <>
      <h1 className="admin-title">Fornecedores</h1>
      {msg && <p className="form-success">{msg}</p>}

      <form className="inline-form variant-form" onSubmit={submit}>
        <input placeholder="Nome" value={nome} onChange={(e) => setNome(e.target.value)} required />
        <input placeholder="E-mail" value={email} onChange={(e) => setEmail(e.target.value)} />
        <input
          placeholder="Prazo (dias)"
          value={prazo}
          onChange={(e) => setPrazo(e.target.value)}
        />
        <button className="btn-secondary" type="submit">
          Criar
        </button>
      </form>

      <table className="admin-table">
        <thead>
          <tr>
            <th>Nome</th>
            <th>E-mail</th>
            <th>Prazo</th>
            <th>Ativo</th>
          </tr>
        </thead>
        <tbody>
          {fornecedores.map((f) => (
            <tr key={f.id}>
              <td>{f.nome}</td>
              <td>{f.email ?? "—"}</td>
              <td>{f.tempo_entrega_dias != null ? `${f.tempo_entrega_dias} dias` : "—"}</td>
              <td>{f.ativo ? "sim" : "não"}</td>
            </tr>
          ))}
          {fornecedores.length === 0 && (
            <tr>
              <td colSpan={4} className="empty">
                Nenhum fornecedor.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </>
  );
}
