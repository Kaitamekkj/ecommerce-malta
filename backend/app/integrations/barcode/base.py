from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class BarcodeInfo:
    encontrado: bool
    nome: str | None = None
    marca: str | None = None
    imagem: str | None = None


class BarcodeProvider(ABC):
    """Consulta de produto por código de barras (EAN/UPC).
    A implementação real usa Open Beauty/Food Facts; o fake atende testes."""

    @abstractmethod
    def lookup(self, codigo_barras: str) -> BarcodeInfo:
        ...
