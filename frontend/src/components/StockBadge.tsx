interface StockBadgeProps {
  disponivel: number | null;
}

/** Faixa de disponibilidade: esgotado (0), últimas unidades (≤5) ou em estoque. */
export default function StockBadge({ disponivel }: StockBadgeProps) {
  if (disponivel === null) return null;

  if (disponivel <= 0) {
    return <span className="stock-badge stock-out">Esgotado</span>;
  }
  if (disponivel <= 5) {
    return (
      <span className="stock-badge stock-low">
        Últimas unidades ({disponivel})
      </span>
    );
  }
  return <span className="stock-badge stock-ok">Em estoque</span>;
}
