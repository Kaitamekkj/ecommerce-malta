import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import BenefitsBar from "../components/BenefitsBar";
import FeaturedCarousel from "../components/FeaturedCarousel";
import Footer from "../components/Footer";
import Header from "../components/Header";
import HeroCarousel from "../components/HeroCarousel";
import ProductCard from "../components/ProductCard";
import PromoBanner from "../components/PromoBanner";
import { catalogApi } from "../services/catalog";
import type { Category, ProductListResponse } from "../types/catalog";

const CATEGORIA_IMG: Record<string, string> = {
  perfumes: "photo-1592945403244-b3fbafd7f539",
  maquiagem: "photo-1596462502278-27bfdc403348",
  acessorios: "photo-1515562141207-7a88fb7ce338",
};
const catImg = (slug: string) =>
  `https://images.unsplash.com/${CATEGORIA_IMG[slug] ?? CATEGORIA_IMG.perfumes}?w=500&q=80&auto=format&fit=crop`;

export default function Catalog() {
  const [searchParams, setSearchParams] = useSearchParams();
  const categoria = searchParams.get("categoria");
  const [categorias, setCategorias] = useState<Category[]>([]);
  const [busca, setBusca] = useState("");
  const [query, setQuery] = useState("");
  const [data, setData] = useState<ProductListResponse | null>(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    catalogApi.getCategorias().then(setCategorias).catch(() => undefined);
  }, []);

  useEffect(() => {
    setError(false);
    setData(null);
    catalogApi
      .getProdutos({ q: query || undefined, categoria: categoria ?? undefined })
      .then(setData)
      .catch(() => setError(true));
  }, [query, categoria]);

  const setCategoria = (slug: string | null) => {
    const next = new URLSearchParams(searchParams);
    if (slug) next.set("categoria", slug);
    else next.delete("categoria");
    setSearchParams(next);
  };

  const tituloSecao = useMemo(() => {
    if (query) return `Resultados para "${query}"`;
    if (categoria) return categorias.find((c) => c.slug === categoria)?.nome ?? "Produtos";
    return "Todos os produtos";
  }, [query, categoria, categorias]);

  const mostrarVitrine = !categoria && !query;

  return (
    <>
      <Header />

      {mostrarVitrine && <HeroCarousel />}
      {mostrarVitrine && <BenefitsBar />}

      <main className="page storefront">
        {mostrarVitrine && categorias.length > 0 && (
          <section className="category-strip">
            <h2 className="section-title">Categorias</h2>
            <div className="category-grid">
              {categorias.map((c) => (
                <button key={c.id} className="category-card" onClick={() => setCategoria(c.slug)}>
                  <img src={catImg(c.slug)} alt={c.nome} loading="lazy" />
                  <span>{c.nome}</span>
                </button>
              ))}
            </div>
          </section>
        )}

        {mostrarVitrine && data && (
          <FeaturedCarousel titulo="Novidades" produtos={data.items} />
        )}

        {mostrarVitrine && <PromoBanner />}

        <section className="products-section">
          <div className="section-head">
            <h2 className="section-title">{tituloSecao}</h2>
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

          {(categoria || query) && (
            <div className="chips filter-chips">
              <button className="chip" onClick={() => { setCategoria(null); setQuery(""); setBusca(""); }}>
                ← Todos os produtos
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
          )}

          {error && <p className="form-error">Não foi possível carregar os produtos.</p>}
          {!error && data && data.items.length === 0 && (
            <p className="empty">Nenhum produto encontrado.</p>
          )}
          {!error && !data && <p className="empty">Carregando...</p>}
          <div className="product-grid">
            {data?.items.map((p) => (
              <ProductCard key={p.id} product={p} />
            ))}
          </div>
        </section>
      </main>

      <Footer />
    </>
  );
}
