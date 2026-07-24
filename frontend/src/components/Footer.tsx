import Logo from "./Logo";

export default function Footer() {
  return (
    <footer className="footer">
      <div className="footer-inner">
        <div className="footer-brand">
          <Logo size={56} />
          <p>
            Beleza e acessórios premium. Perfumes, maquiagem e joias com a assinatura Malta.
          </p>
        </div>
        <div className="footer-col">
          <h4>Institucional</h4>
          <a href="#">Sobre a Malta</a>
          <a href="#">Nossas lojas</a>
          <a href="#">Trabalhe conosco</a>
        </div>
        <div className="footer-col">
          <h4>Ajuda</h4>
          <a href="#">Central de atendimento</a>
          <a href="#">Trocas e devoluções</a>
          <a href="#">Rastrear pedido</a>
        </div>
        <div className="footer-col">
          <h4>Pagamento &amp; entrega</h4>
          <p className="footer-note">PIX, cartão e boleto</p>
          <p className="footer-note">Frete grátis acima de R$ 299</p>
          <p className="footer-note">Enviamos para todo o Brasil</p>
        </div>
      </div>
      <div className="footer-bottom">
        <span>© {new Date().getFullYear()} Malta E-commerce — projeto demonstrativo</span>
      </div>
    </footer>
  );
}
