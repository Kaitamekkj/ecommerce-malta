import enum
from datetime import datetime, timezone

from sqlalchemy import JSON, BigInteger, Boolean, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class TipoProduto(str, enum.Enum):
    FISICO = "fisico"
    DROPSHIPPING = "dropshipping"


class Category(Base):
    __tablename__ = "categorias"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(80), unique=True)
    slug: Mapped[str] = mapped_column(String(80), unique=True, index=True)

    produtos: Mapped[list["Product"]] = relationship(back_populates="categoria")


class Brand(Base):
    __tablename__ = "marcas"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(80), unique=True)
    slug: Mapped[str] = mapped_column(String(80), unique=True, index=True)

    produtos: Mapped[list["Product"]] = relationship(back_populates="marca")


class Supplier(Base):
    __tablename__ = "fornecedores"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120), unique=True)
    email: Mapped[str | None] = mapped_column(String(255), default=None)
    telefone: Mapped[str | None] = mapped_column(String(20), default=None)
    api_url: Mapped[str | None] = mapped_column(String(255), default=None)
    tempo_entrega_dias: Mapped[int | None] = mapped_column(Integer, default=None)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)

    produtos: Mapped[list["Product"]] = relationship(back_populates="fornecedor")


class Product(Base):
    __tablename__ = "produtos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(160))
    slug: Mapped[str] = mapped_column(String(180), unique=True, index=True)
    descricao: Mapped[str | None] = mapped_column(Text, default=None)
    tipo_produto: Mapped[TipoProduto] = mapped_column(
        Enum(TipoProduto, values_callable=lambda e: [m.value for m in e]),
        default=TipoProduto.FISICO,
    )
    categoria_id: Mapped[int] = mapped_column(ForeignKey("categorias.id"))
    marca_id: Mapped[int | None] = mapped_column(ForeignKey("marcas.id"), default=None)
    fornecedor_id: Mapped[int | None] = mapped_column(ForeignKey("fornecedores.id"), default=None)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    categoria: Mapped[Category] = relationship(back_populates="produtos")
    marca: Mapped[Brand | None] = relationship(back_populates="produtos")
    fornecedor: Mapped[Supplier | None] = relationship(back_populates="produtos")
    variantes: Mapped[list["ProductVariant"]] = relationship(
        back_populates="produto", cascade="all, delete-orphan", order_by="ProductVariant.id"
    )
    imagens: Mapped[list["ProductImage"]] = relationship(
        back_populates="produto", cascade="all, delete-orphan", order_by="ProductImage.ordem"
    )


class ProductVariant(Base):
    __tablename__ = "produto_variantes"

    id: Mapped[int] = mapped_column(primary_key=True)
    produto_id: Mapped[int] = mapped_column(ForeignKey("produtos.id", ondelete="CASCADE"), index=True)
    sku: Mapped[str] = mapped_column(String(60), unique=True, index=True)
    codigo_barras: Mapped[str | None] = mapped_column(String(48), default=None)
    # ex.: {"cor": "preto", "tamanho": "M"} — produto simples usa {}
    atributos: Mapped[dict] = mapped_column(JSON, default=dict)
    preco_centavos: Mapped[int] = mapped_column(BigInteger)
    preco_promocional_centavos: Mapped[int | None] = mapped_column(BigInteger, default=None)
    promocao_inicio: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    promocao_fim: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    peso_gramas: Mapped[int | None] = mapped_column(Integer, default=None)
    altura_cm: Mapped[int | None] = mapped_column(Integer, default=None)
    largura_cm: Mapped[int | None] = mapped_column(Integer, default=None)
    comprimento_cm: Mapped[int | None] = mapped_column(Integer, default=None)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)

    produto: Mapped[Product] = relationship(back_populates="variantes")

    @property
    def em_promocao(self) -> bool:
        if self.preco_promocional_centavos is None:
            return False
        now = datetime.now(timezone.utc)
        inicio = self._aware(self.promocao_inicio)
        fim = self._aware(self.promocao_fim)
        if inicio and now < inicio:
            return False
        if fim and now > fim:
            return False
        return True

    @property
    def preco_vigente_centavos(self) -> int:
        if self.em_promocao:
            return self.preco_promocional_centavos  # type: ignore[return-value]
        return self.preco_centavos

    @staticmethod
    def _aware(dt: datetime | None) -> datetime | None:
        if dt is not None and dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt


class ProductImage(Base):
    __tablename__ = "produto_imagens"

    id: Mapped[int] = mapped_column(primary_key=True)
    produto_id: Mapped[int] = mapped_column(ForeignKey("produtos.id", ondelete="CASCADE"), index=True)
    url: Mapped[str] = mapped_column(String(500))
    alt: Mapped[str | None] = mapped_column(String(160), default=None)
    ordem: Mapped[int] = mapped_column(Integer, default=0)

    produto: Mapped[Product] = relationship(back_populates="imagens")
