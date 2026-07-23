from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class SupplierOrderResult:
    external_id: str
    status: str  # criado | confirmado | erro
    custo_centavos: int


@dataclass
class TrackingInfo:
    status: str  # confirmado | enviado | entregue
    codigo_rastreio: str | None


class SupplierProvider(ABC):
    """Contrato de integração com a API de um fornecedor dropship.
    O fornecedor real (Tiny/Bling/etc — §14) implementaria esta mesma interface."""

    @abstractmethod
    def criar_pedido(self, *, itens: list[dict]) -> SupplierOrderResult:
        """itens: [{sku, quantidade, ...}]. Retorna o pedido criado no fornecedor."""

    @abstractmethod
    def consultar_estoque(self, sku: str) -> int:
        ...

    @abstractmethod
    def consultar_preco(self, sku: str) -> int:
        """Preço de venda sugerido em centavos."""

    @abstractmethod
    def consultar_rastreio(self, external_id: str) -> TrackingInfo:
        ...
