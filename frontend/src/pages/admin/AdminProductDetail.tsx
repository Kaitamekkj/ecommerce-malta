import { useEffect, useState, type FormEvent } from "react";
import { useLocation, useParams } from "react-router-dom";
import { adminApi, type StockItem } from "../../services/admin";
import { ApiError } from "../../services/api";
import { formatBRL } from "../../utils/money";
import type { Product } from "../../types/catalog";

export default function AdminProductDetail() {
  const { id } = useParams<{ id: string }>();
  const location = useLocation();
  const produtoId = Number(id);
  const [product, setProduct] = useState<Product | null>(null);
  const [stockByVariant, setStockByVariant] = useState<Record<number, StockItem[]>>({});
  const [msg, setMsg] = useState<string | null>(null);

  // formulário de nova variante
  const [sku, setSku] = useState("");
  const [preco, setPreco] = useState("");
  const [atributo, setAtributo] = useState("");
  const [imgUrl, setImgUrl] = useState("");
  // código de barras vindo do cadastro (state de navegação) ou digitado aqui
  const [codigoBarras, setCodigoBarras] = useState(
    (location.state as { codigoBarras?: string } | null)?.codigoBarras ?? ""
  );

  const load = async () => {
    const p = await adminApi.getProduto(produtoId);
    setProduct(p);
    const map: Record<number, StockItem[]> = {};
    for (const v of p.variantes) {
      map[v.id] = await adminApi.listStock(v.id).catch(() => []);
    }
    setStockByVariant(map);
  };

  useEffect(() => {
    load().catch(() => setMsg("Erro ao carregar produto"));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [produtoId]);

  const run = async (fn: () => Promise<unknown>, ok: string) => {
    setMsg(null);
    try {
      await fn();
      await load();
      setMsg(ok);
    } catch (err) {
      setMsg(err instanceof ApiError ? err.message : "Erro");
    }
  };

  const addVariante = (e: FormEvent) => {
    e.preventDefault();
    const centavos = Math.round(parseFloat(preco.replace(",", ".")) * 100);
    if (!sku || !centavos) return;
    const atributos = atributo ? { opcao: atributo } : {};
    run(
      () =>
        adminApi
          .createVariante(produtoId, {
            sku,
            preco_centavos: centavos,
            atributos,
            codigo_barras: codigoBarras.trim() || null,
            ativo: true,
          })
          .then(() => {
            setSku("");
            setPreco("");
            setAtributo("");
            setCodigoBarras("");
          }),
      "Variante adicionada"
    );
  };

  const addImagem = (e: FormEvent) => {
    e.preventDefault();
    if (!imgUrl) return;
    run(() => adminApi.addImagem(produtoId, imgUrl).then(() => setImgUrl("")), "Imagem adicionada");
  };

  const darEntrada = async (varianteId: number) => {
    const qtd = Number(prompt("Quantidade a dar entrada no estoque:"));
    if (!qtd || qtd <= 0) return;
    let itens = stockByVariant[varianteId] ?? [];
    if (itens.length === 0) {
      const novo = await adminApi.createStockItem(varianteId, 5);
      itens = [novo];
    }
    run(() => adminApi.entradaStock(itens[0].id, qtd, "Entrada manual (admin)"), "Estoque atualizado");
  };

  if (!product) return <p className="empty">{msg ?? "Carregando..."}</p>;

  return (
    <>
      <h1 className="admin-title">{product.nome}</h1>
      {msg && <p className="form-success">{msg}</p>}

      <section className="admin-panel">
        <h2>Variantes e estoque</h2>
        <table className="admin-table">
          <thead>
            <tr>
              <th>SKU</th>
              <th>Opção</th>
              <th>Cód. barras</th>
              <th>Preço</th>
              <th>Disponível</th>
              <th>Ações</th>
            </tr>
          </thead>
          <tbody>
            {product.variantes.map((v) => {
              const disp = (stockByVariant[v.id] ?? []).reduce((s, i) => s + i.disponivel, 0);
              return (
                <tr key={v.id}>
                  <td>{v.sku}</td>
                  <td>{Object.values(v.atributos).join(", ") || "—"}</td>
                  <td>{v.codigo_barras || "—"}</td>
                  <td>{formatBRL(v.preco_vigente_centavos)}</td>
                  <td>{disp}</td>
                  <td>
                    <button className="link-btn" onClick={() => darEntrada(v.id)}>
                      Dar entrada
                    </button>
                  </td>
                </tr>
              );
            })}
            {product.variantes.length === 0 && (
              <tr>
                <td colSpan={6} className="empty">
                  Nenhuma variante. Adicione abaixo.
                </td>
              </tr>
            )}
          </tbody>
        </table>

        <form className="inline-form variant-form" onSubmit={addVariante}>
          <input placeholder="SKU" value={sku} onChange={(e) => setSku(e.target.value)} required />
          <input
            placeholder="Opção (ex. 50ml)"
            value={atributo}
            onChange={(e) => setAtributo(e.target.value)}
          />
          <input
            placeholder="Código de barras"
            value={codigoBarras}
            onChange={(e) => setCodigoBarras(e.target.value)}
            inputMode="numeric"
          />
          <input
            placeholder="Preço (R$)"
            value={preco}
            onChange={(e) => setPreco(e.target.value)}
            required
          />
          <button className="btn-secondary" type="submit">
            Adicionar variante
          </button>
        </form>
      </section>

      <section className="admin-panel">
        <h2>Imagens</h2>
        <div className="admin-images">
          {product.imagens.map((img) => (
            <img key={img.id} src={img.url} alt={img.alt ?? product.nome} />
          ))}
          {product.imagens.length === 0 && <p className="empty">Nenhuma imagem.</p>}
        </div>
        <form className="inline-form" onSubmit={addImagem}>
          <input
            placeholder="URL da imagem"
            value={imgUrl}
            onChange={(e) => setImgUrl(e.target.value)}
          />
          <button className="btn-secondary" type="submit">
            Adicionar
          </button>
        </form>
      </section>
    </>
  );
}
