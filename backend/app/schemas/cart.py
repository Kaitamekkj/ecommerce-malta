from pydantic import BaseModel, Field

from app.models.customer import TipoCupom


class AddItemIn(BaseModel):
    variante_id: int
    quantidade: int = Field(default=1, gt=0)


class UpdateItemIn(BaseModel):
    quantidade: int = Field(gt=0)


class CouponApplyIn(BaseModel):
    codigo: str = Field(min_length=1, max_length=30)


class ShippingIn(BaseModel):
    cep: str = Field(pattern=r"^\d{8}$")


class CartItemOut(BaseModel):
    variante_id: int
    produto_slug: str
    produto_nome: str
    variante_label: str
    sku: str
    imagem: str | None
    preco_unitario_centavos: int
    quantidade: int
    subtotal_centavos: int
    disponivel: int
    indisponivel: bool


class CouponSummary(BaseModel):
    codigo: str
    tipo: TipoCupom
    valor: int


class CartOut(BaseModel):
    itens: list[CartItemOut]
    cupom: CouponSummary | None
    cep_frete: str | None
    subtotal_centavos: int
    desconto_centavos: int
    frete_centavos: int
    total_centavos: int
    total_itens: int
    tem_indisponivel: bool
