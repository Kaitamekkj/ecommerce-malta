import hashlib
import secrets

from app.integrations.suppliers.base import (
    SupplierOrderResult,
    SupplierProvider,
    TrackingInfo,
)


def _hash_int(seed: str, mod: int) -> int:
    return int(hashlib.sha256(seed.encode()).hexdigest(), 16) % mod


class FakeSupplierProvider(SupplierProvider):
    """Fornecedor simulado, sem chamadas externas. Valores determinísticos
    por SKU para que estoque/preço sejam estáveis entre chamadas."""

    def criar_pedido(self, *, itens: list[dict]) -> SupplierOrderResult:
        custo = sum(
            self.consultar_preco(i["sku"]) * i.get("quantidade", 1) * 60 // 100  # ~60% do preço
            for i in itens
        )
        return SupplierOrderResult(
            external_id=f"SUP-{secrets.token_hex(8).upper()}",
            status="confirmado",
            custo_centavos=custo,
        )

    def consultar_estoque(self, sku: str) -> int:
        # 50 a 249 unidades, estável por SKU
        return 50 + _hash_int(sku, 200)

    def consultar_preco(self, sku: str) -> int:
        # R$ 80,00 a R$ 279,99, estável por SKU
        return 8000 + _hash_int(f"preco-{sku}", 20000)

    def consultar_rastreio(self, external_id: str) -> TrackingInfo:
        # avança determinística e monotonicamente
        estagio = _hash_int(external_id, 3)
        status = ["confirmado", "enviado", "entregue"][estagio]
        rastreio = None
        if status in ("enviado", "entregue"):
            rastreio = f"DS{_hash_int(external_id, 10**9):09d}BR"
        return TrackingInfo(status=status, codigo_rastreio=rastreio)
