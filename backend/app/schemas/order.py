from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.order import MetodoPagamento, OrderStatus, PaymentStatus


class CardData(BaseModel):
    numero: str = Field(min_length=13, max_length=19)
    nome: str = Field(min_length=2, max_length=120)
    validade: str = Field(pattern=r"^\d{2}/\d{2}$")
    cvv: str = Field(pattern=r"^\d{3,4}$")


class CheckoutIn(BaseModel):
    endereco_id: int
    metodo: MetodoPagamento
    cartao: CardData | None = None


class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    metodo: MetodoPagamento
    status: PaymentStatus
    valor_centavos: int
    external_ref: str
    pix_copia_cola: str | None
    boleto_linha_digitavel: str | None
    expira_em: datetime | None


class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    produto_nome: str
    variante_label: str
    sku: str
    preco_unitario_centavos: int
    quantidade: int
    subtotal_centavos: int


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: OrderStatus
    metodo_pagamento: MetodoPagamento
    subtotal_centavos: int
    desconto_centavos: int
    frete_centavos: int
    total_centavos: int
    cupom_codigo: str | None
    endereco_cep: str
    endereco_logradouro: str
    endereco_numero: str
    endereco_complemento: str | None
    endereco_bairro: str
    endereco_cidade: str
    endereco_uf: str
    created_at: datetime
    pago_em: datetime | None
    itens: list[OrderItemOut]
    pagamento: PaymentOut | None


class OrderListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: OrderStatus
    total_centavos: int
    created_at: datetime


class WebhookIn(BaseModel):
    external_ref: str
    status: PaymentStatus


class SimularIn(BaseModel):
    aprovar: bool = True
