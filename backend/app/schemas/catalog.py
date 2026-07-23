from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.catalog import TipoProduto


class CategoryIn(BaseModel):
    nome: str = Field(min_length=2, max_length=80)
    slug: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")


class CategoryOut(CategoryIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class BrandIn(BaseModel):
    nome: str = Field(min_length=1, max_length=80)
    slug: str = Field(min_length=1, max_length=80, pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")


class BrandOut(BrandIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class SupplierIn(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    email: str | None = None
    telefone: str | None = None
    api_url: str | None = None
    tempo_entrega_dias: int | None = Field(default=None, ge=0)
    ativo: bool = True


class SupplierOut(SupplierIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class VariantIn(BaseModel):
    sku: str = Field(min_length=2, max_length=60)
    codigo_barras: str | None = Field(default=None, max_length=48)
    atributos: dict[str, str] = Field(default_factory=dict)
    preco_centavos: int = Field(gt=0)
    preco_promocional_centavos: int | None = Field(default=None, gt=0)
    promocao_inicio: datetime | None = None
    promocao_fim: datetime | None = None
    peso_gramas: int | None = Field(default=None, ge=0)
    altura_cm: int | None = Field(default=None, ge=0)
    largura_cm: int | None = Field(default=None, ge=0)
    comprimento_cm: int | None = Field(default=None, ge=0)
    ativo: bool = True

    @model_validator(mode="after")
    def promo_menor_que_preco(self):
        if (
            self.preco_promocional_centavos is not None
            and self.preco_promocional_centavos >= self.preco_centavos
        ):
            raise ValueError("preço promocional deve ser menor que o preço normal")
        return self


class VariantOut(VariantIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    em_promocao: bool
    preco_vigente_centavos: int


class ImageIn(BaseModel):
    url: str = Field(min_length=5, max_length=500)
    alt: str | None = Field(default=None, max_length=160)
    ordem: int = 0


class ImageOut(ImageIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ProductIn(BaseModel):
    nome: str = Field(min_length=2, max_length=160)
    slug: str = Field(min_length=2, max_length=180, pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")
    descricao: str | None = None
    tipo_produto: TipoProduto = TipoProduto.FISICO
    categoria_id: int
    marca_id: int | None = None
    fornecedor_id: int | None = None
    ativo: bool = True


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    slug: str
    descricao: str | None
    tipo_produto: TipoProduto
    ativo: bool
    created_at: datetime
    categoria: CategoryOut
    marca: BrandOut | None
    fornecedor: SupplierOut | None
    variantes: list[VariantOut]
    imagens: list[ImageOut]


class ProductListItem(BaseModel):
    """Card da vitrine: produto + menor preço vigente entre as variantes ativas."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    slug: str
    categoria: CategoryOut
    marca: BrandOut | None
    imagem: str | None
    preco_centavos: int | None
    preco_vigente_centavos: int | None
    em_promocao: bool


class ProductListResponse(BaseModel):
    items: list[ProductListItem]
    total: int
    page: int
    page_size: int
