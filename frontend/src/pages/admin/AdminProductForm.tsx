import { useEffect, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { adminApi, type BarcodeLookup } from "../../services/admin";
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

  // busca por código de barras
  const [codigoBarras, setCodigoBarras] = useState("");
  const [buscando, setBuscando] = useState(false);
  const [lookup, setLookup] = useState<BarcodeLookup | null>(null);
  const [lookupMsg, setLookupMsg] = useState<string | null>(null);

  useEffect(() => {
    adminApi.listCategorias().then((cs) => {
      setCategorias(cs);
      if (cs[0]) setCategoriaId(cs[0].id);
    });
  }, []);

  const buscarCodigo = async () => {
    const cod = codigoBarras.trim();
    if (!cod) return;
    setBuscando(true);
    setLookupMsg(null);
    setLookup(null);
    try {
      const res = await adminApi.buscarCodigoBarras(cod);
      if (res.encontrado) {
        setLookup(res);
        if (res.nome) setNome(res.nome);
        setLookupMsg(null);
      } else {
        setLookupMsg("Produto não encontrado para este código — preencha os dados manualmente.");
      }
    } catch (err) {
      setLookupMsg(err instanceof ApiError ? err.message : "Erro ao consultar o código.");
    } finally {
      setBuscando(false);
    }
  };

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
      // leva o código de barras para pré-preencher a primeira variante
      navigate(`/admin/produtos/${prod.id}`, {
        state: { codigoBarras: codigoBarras.trim() || undefined },
      });
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Erro ao criar produto");
    } finally {
      setSaving(false);
    }
  };

  return (
    <>
      <h1 className="admin-title">Novo produto</h1>

      <section className="admin-panel barcode-panel">
        <h2>Buscar por código de barras</h2>
        <p className="sku-note">
          Informe o código de barras (EAN/UPC) para preencher o produto automaticamente via
          Open Beauty/Food Facts.
        </p>
        <div className="inline-form">
          <input
            placeholder="Ex.: 3017620422003"
            value={codigoBarras}
            onChange={(e) => setCodigoBarras(e.target.value)}
            inputMode="numeric"
          />
          <button
            className="btn-secondary"
            type="button"
            onClick={buscarCodigo}
            disabled={buscando || !codigoBarras.trim()}
          >
            {buscando ? "Buscando..." : "Buscar"}
          </button>
        </div>
        {lookupMsg && <p className="form-error barcode-msg">{lookupMsg}</p>}
        {lookup?.encontrado && (
          <div className="barcode-result">
            {lookup.imagem ? (
              <img src={lookup.imagem} alt={lookup.nome ?? ""} />
            ) : (
              <div className="barcode-noimg">sem imagem</div>
            )}
            <div>
              <span className="barcode-ok">✓ Produto encontrado</span>
              <strong>{lookup.nome}</strong>
              {lookup.marca && <span className="barcode-brand">{lookup.marca}</span>}
              <span className="sku-note">Confirme os dados abaixo e ajuste se necessário.</span>
            </div>
          </div>
        )}
      </section>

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
