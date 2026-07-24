const BENEFITS = [
  { icon: "🚚", titulo: "Frete grátis", texto: "Nas compras acima de R$ 299" },
  { icon: "🔒", titulo: "Pagamento seguro", texto: "PIX, cartão e boleto" },
  { icon: "↩️", titulo: "Troca fácil", texto: "Até 7 dias para devolver" },
  { icon: "📦", titulo: "Entrega nacional", texto: "Enviamos para todo o Brasil" },
];

export default function BenefitsBar() {
  return (
    <div className="benefits-bar">
      <div className="benefits-inner">
        {BENEFITS.map((b) => (
          <div key={b.titulo} className="benefit">
            <span className="benefit-icon">{b.icon}</span>
            <div>
              <strong>{b.titulo}</strong>
              <span>{b.texto}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
