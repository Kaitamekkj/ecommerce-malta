import { useEffect, useState } from "react";
import Header from "../components/Header";
import ProductCard from "../components/ProductCard";
import { catalogApi } from "../services/catalog";
import type { Category, ProductListResponse } from "../types/catalog";

export default function Catalog() {
  const [categorias, setCategorias] = useState<Category[]>([]);
  const [categoria, setCategoria] = useState<string | null>(null);
  const [busca, setBusca] = useState("");
  const [query, setQuery] = useState("");
  const [data, setData] = useState<ProductListResponse | null>(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    catalogApi.getCategorias().then(setCategorias).catch(() => undefined);
  }, []);

  useEffect(() => {
    setError(false);
    catalogApi
      .getProdutos({ q: query || undefined, categoria: categoria ?? undefined })
      .then(setData)
      .catch(() => setError(true));
  }, [query, categoria]);

  return (
    <>
      <Header />
      <main className="page">
        <div className="catalog-toolbar">
          <div className="chips">
            <button
              className={`chip ${categoria === null ? "chip-active" : ""}`}
              onClick={() => setCategoria(null)}
            >
              Todos
            </button>
            {categorias.map((c) => (
              <button
                key={c.id}
                className={`chip ${categoria === c.slug ? "chip-active" : ""}`}
                onClick={() => setCategoria(c.slug)}
              >
                {c.nome}
              </button>
            ))}
          </div>
          <form
            className="search"
            onSubmit={(e) => {
              e.preventDefault();
              setQuery(busca.trim());
            }}
          >
            <input
              placeholder="Buscar produtos..."
              value={busca}
              onChange={(e) => setBusca(e.target.value)}
            />
            <button className="btn-primary" type="submit">
              Buscar
            </button>
          </form>
        </div>

        {error && <p className="form-error">Não foi possível carregar os produtos.</p>}
        {!error && data && data.items.length === 0 && (
          <p className="empty">Nenhum produto encontrado.</p>
        )}
        <div className="product-grid">
          {data?.items.map((p) => (
            <ProductCard key={p.id} product={p} />
          ))}
        </div>
      </main>
    </>
  );
}
