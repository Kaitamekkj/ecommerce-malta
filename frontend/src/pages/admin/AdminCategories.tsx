import { useEffect, useState, type FormEvent } from "react";
import { adminApi } from "../../services/admin";
import { ApiError } from "../../services/api";

interface Categoria {
  id: number;
  nome: string;
  slug: string;
}

function slugify(s: string): string {
  return s
    .toLowerCase()
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/(^-|-$)/g, "");
}

export default function AdminCategories() {
  const [categorias, setCategorias] = useState<Categoria[]>([]);
  const [nome, setNome] = useState("");
  const [msg, setMsg] = useState<string | null>(null);
  const [erro, setErro] = useState(false);
  const [saving, setSaving] = useState(false);

  const load = () => adminApi.listCategorias().then(setCategorias).catch(() => undefined);

  useEffect(() => {
    load();
  }, []);

  const slug = slugify(nome);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setMsg(null);
    setErro(false);
    if (slug.length < 2) {
      setErro(true);
      setMsg("Informe um nome válido para a categoria.");
      return;
    }
    setSaving(true);
    try {
      await adminApi.createCategoria(nome.trim(), slug);
      setNome("");
      await load();
      setMsg("Categoria criada com sucesso.");
    } catch (err) {
      setErro(true);
      setMsg(err instanceof ApiError ? err.message : "Erro ao criar categoria.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <>
      <h1 className="admin-title">Categorias</h1>
      <p className="sku-note">
        Categorias organizam o catálogo e aparecem na loja e no cadastro de produtos. O endereço
        (slug) é gerado automaticamente a partir do nome.
      </p>

      {msg && <p className={erro ? "form-error" : "form-success"}>{msg}</p>}

      <form className="inline-form variant-form" onSubmit={submit}>
        <input
          placeholder="Nome da categoria (ex.: Skincare)"
          value={nome}
          onChange={(e) => setNome(e.target.value)}
          required
        />
        <button className="btn-primary" type="submit" disabled={saving}>
          {saving ? "Criando..." : "Criar categoria"}
        </button>
      </form>
      {nome && (
        <p className="sku-note">
          slug: <strong>{slug || "—"}</strong>
        </p>
      )}

      <table className="admin-table">
        <thead>
          <tr>
            <th>Nome</th>
            <th>Slug</th>
          </tr>
        </thead>
        <tbody>
          {categorias.map((c) => (
            <tr key={c.id}>
              <td>{c.nome}</td>
              <td>{c.slug}</td>
            </tr>
          ))}
          {categorias.length === 0 && (
            <tr>
              <td colSpan={2} className="empty">
                Nenhuma categoria cadastrada.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </>
  );
}
