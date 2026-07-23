export interface CartItem {
  variante_id: number;
  produto_slug: string;
  produto_nome: string;
  variante_label: string;
  sku: string;
  imagem: string | null;
  preco_unitario_centavos: number;
  quantidade: number;
  subtotal_centavos: number;
  disponivel: number;
  indisponivel: boolean;
}

export interface CartCoupon {
  codigo: string;
  tipo: "percentual" | "fixo";
  valor: number;
}

export interface Cart {
  itens: CartItem[];
  cupom: CartCoupon | null;
  cep_frete: string | null;
  subtotal_centavos: number;
  desconto_centavos: number;
  frete_centavos: number;
  total_centavos: number;
  total_itens: number;
  tem_indisponivel: boolean;
}
