export type OrderStatus =
  | "aguardando_pagamento"
  | "pago"
  | "em_separacao"
  | "enviado"
  | "entregue"
  | "pagamento_recusado"
  | "cancelado"
  | "devolvido";

export type MetodoPagamento = "pix" | "cartao" | "boleto";
export type PaymentStatus = "pendente" | "aprovado" | "recusado" | "expirado" | "estornado";

export interface OrderEvent {
  status: OrderStatus;
  nota: string | null;
  created_at: string;
}

export interface Payment {
  id: number;
  metodo: MetodoPagamento;
  status: PaymentStatus;
  valor_centavos: number;
  external_ref: string;
  pix_copia_cola: string | null;
  boleto_linha_digitavel: string | null;
  expira_em: string | null;
}

export interface OrderItem {
  produto_nome: string;
  variante_label: string;
  sku: string;
  preco_unitario_centavos: number;
  quantidade: number;
  subtotal_centavos: number;
}

export interface Order {
  id: number;
  status: OrderStatus;
  metodo_pagamento: MetodoPagamento;
  subtotal_centavos: number;
  desconto_centavos: number;
  frete_centavos: number;
  total_centavos: number;
  cupom_codigo: string | null;
  endereco_cep: string;
  endereco_logradouro: string;
  endereco_numero: string;
  endereco_complemento: string | null;
  endereco_bairro: string;
  endereco_cidade: string;
  endereco_uf: string;
  codigo_rastreio: string | null;
  transportadora: string | null;
  created_at: string;
  pago_em: string | null;
  itens: OrderItem[];
  pagamento: Payment | null;
  eventos: OrderEvent[];
}

export interface OrderListItem {
  id: number;
  status: OrderStatus;
  total_centavos: number;
  created_at: string;
}

export interface OrderAdminItem {
  id: number;
  status: OrderStatus;
  metodo_pagamento: MetodoPagamento;
  total_centavos: number;
  created_at: string;
}

export interface CardData {
  numero: string;
  nome: string;
  validade: string;
  cvv: string;
}
