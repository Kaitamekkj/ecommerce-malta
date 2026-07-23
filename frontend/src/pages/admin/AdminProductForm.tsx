import { useEffect, useState, type FormEvent } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { adminApi } from "../../services/admin";
import { ApiError } from "../../services/api";

function slugify(s: string): string {
  return s
    .toLowerCase()
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/(^-|-$)/g, "");
}

export default function AdminProductForm() {
  const navigate = useNavigate();
  const [categorias, setCategorias] = useState<{ id: number; nome: string }[]>([]);
  const [nome, setNome] = useState("");
  const [descricao, setDescricao] = useState("");
  const [categoriaId, setCategoriaId] = useState<number | "">("");
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    adminApi.listCategorias().then((cs) => {
      setCategorias(cs);
      if (cs[0]) setCategoriaId(cs[0].id);
    });
  }, []);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    if (!categoriaId) {
      setError("Selecione uma categoria");
      return;
    }
    setError(null);
    setSaving(true);
    try {
      const prod = await adminApi.createProduto({
        nome,
        slug: slugify(nome),
        descricao: descricao || null,
        categoria_id: categoriaId,
        tipo_produto: "fisico",
        ativo: true,
      });
      navigate(`/admin/produtos/${prod.id}`);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Erro ao criar produto");
    } finally {
      setSaving(false);
    }
  };

  return (
    <>
      <h1 className="admin-title">Novo produto</h1>
      <form className="stack admin-form" onSubmit={submit}>
        {error && <p className="form-error">{error}</p>}
        <label className="field">
          Nome
          <input value={nome} onChange={(e) => setNome(e.target.value)} required minLength={2} />
        </label>
        {nome && <p className="sku-note">slug: {slugify(nome)}</p>}
        <label className="field">
          Descrição
          <textarea value={descricao} onChange={(e) => setDescricao(e.target.value)} rows={3} />
        </label>
        <label className="field">
          Categoria
          <select value={categoriaId} onChange={(e) => setCategoriaId(Number(e.target.value))}>
            {categorias.map((c) => (
              <option key={c.id} value={c.id}>
                {c.nome}
              </option>
            ))}
          </select>
        </label>
        <div className="field-row">
          <button className="btn-primary" type="submit" disabled={saving}>
            {saving ? "Criando..." : "Criar e configurar variantes"}
          </button>
          <button className="btn-secondary" type="button" onClick={() => navigate("/admin/produtos")}>
            Cancelar
          </button>
        </div>
      </form>
    </>
  );
}

export { AdminProductForm };
