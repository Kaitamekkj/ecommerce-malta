import { useRef } from "react";
import ProductCard from "./ProductCard";
import type { ProductListItem } from "../types/catalog";

interface Props {
  titulo: string;
  produtos: ProductListItem[];
}

export default function FeaturedCarousel({ titulo, produtos }: Props) {
  const trackRef = useRef<HTMLDivElement>(null);

  const scroll = (dir: number) => {
    trackRef.current?.scrollBy({ left: dir * 280, behavior: "smooth" });
  };

  if (produtos.length === 0) return null;

  return (
    <section className="featured">
      <div className="featured-head">
        <h2 className="section-title">{titulo}</h2>
        <div className="featured-nav">
          <button aria-label="Anterior" onClick={() => scroll(-1)}>
            ‹
          </button>
          <button aria-label="Próximo" onClick={() => scroll(1)}>
            ›
          </button>
        </div>
      </div>
      <div className="featured-track" ref={trackRef}>
        {produtos.map((p) => (
          <div key={p.id} className="featured-item">
            <ProductCard product={p} />
          </div>
        ))}
      </div>
    </section>
  );
}
