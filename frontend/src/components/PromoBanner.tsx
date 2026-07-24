import { useNavigate } from "react-router-dom";

const IMG =
  "https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?w=1600&q=80&auto=format&fit=crop";

export default function PromoBanner() {
  const navigate = useNavigate();
  return (
    <section
      className="promo-banner"
      style={{ backgroundImage: `url(${IMG})` }}
    >
      <div className="promo-banner-overlay" />
      <div className="promo-banner-content">
        <span className="promo-banner-kicker">Ofertas da semana</span>
        <h2>Até 20% OFF em maquiagem</h2>
        <p>Use o cupom BEMVINDO10 e ganhe mais 10% na primeira compra.</p>
        <button className="btn-primary" onClick={() => navigate("/?categoria=maquiagem")}>
          Aproveitar ofertas
        </button>
      </div>
    </section>
  );
}
