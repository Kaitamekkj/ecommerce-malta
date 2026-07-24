import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

interface Slide {
  imagem: string;
  titulo: string;
  subtitulo: string;
  cta: string;
  href: string;
}

const IMG = (id: string) =>
  `https://images.unsplash.com/${id}?w=1600&q=80&auto=format&fit=crop`;

const SLIDES: Slide[] = [
  {
    imagem: IMG("photo-1596462502278-27bfdc403348"),
    titulo: "Coleção Dourada",
    subtitulo: "Fragrâncias e joias que definem presença",
    cta: "Explorar perfumes",
    href: "/?categoria=perfumes",
  },
  {
    imagem: IMG("photo-1512496015851-a90fb38ba796"),
    titulo: "Beleza que brilha",
    subtitulo: "Maquiagem de alta cobertura com acabamento premium",
    cta: "Ver maquiagem",
    href: "/?categoria=maquiagem",
  },
  {
    imagem: IMG("photo-1523293182086-7651a899d37f"),
    titulo: "Acessórios Malta",
    subtitulo: "Detalhes em ouro para completar seu estilo",
    cta: "Descobrir acessórios",
    href: "/?categoria=acessorios",
  },
];

export default function HeroCarousel() {
  const [index, setIndex] = useState(0);
  const navigate = useNavigate();

  useEffect(() => {
    const t = setInterval(() => setIndex((i) => (i + 1) % SLIDES.length), 5000);
    return () => clearInterval(t);
  }, []);

  return (
    <div className="hero">
      {SLIDES.map((slide, i) => (
        <div
          key={i}
          className={`hero-slide ${i === index ? "active" : ""}`}
          style={{ backgroundImage: `url(${slide.imagem})` }}
        >
          <div className="hero-overlay" />
          <div className="hero-content">
            <span className="hero-kicker">Malta</span>
            <h2 className="hero-title">{slide.titulo}</h2>
            <p className="hero-subtitle">{slide.subtitulo}</p>
            <button className="btn-primary hero-cta" onClick={() => navigate(slide.href)}>
              {slide.cta}
            </button>
          </div>
        </div>
      ))}
      <div className="hero-dots">
        {SLIDES.map((_, i) => (
          <button
            key={i}
            className={`hero-dot ${i === index ? "active" : ""}`}
            aria-label={`Slide ${i + 1}`}
            onClick={() => setIndex(i)}
          />
        ))}
      </div>
    </div>
  );
}
