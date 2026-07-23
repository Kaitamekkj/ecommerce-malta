"""Seed de estoque para os produtos de demonstração.

Uso: docker compose exec backend python -m app.database.seed_stock
Cria um StockItem por variante e dá entrada inicial. Para o produto
dropshipping, cria também estoque na origem do fornecedor.
"""
from app.database.session import SessionLocal
from app.models.catalog import ProductVariant, TipoProduto
from app.models.stock import OrigemEstoque, StockItem
from app.services.stock_service import StockService

# quantidade inicial por SKU (deixa alguns baixos/esgotados de propósito)
QUANTIDADES = {
    "PERF-ND-50": 30,
    "PERF-ND-100": 12,
    "BAT-IMP-RUBI": 40,
    "BAT-IMP-NUDE": 3,   # últimas unidades
    "BAT-IMP-VINHO": 0,  # esgotado
    "PAL-OURO-12": 18,
}


def seed_stock() -> None:
    with SessionLocal() as db:
        if db.query(StockItem).count() > 0:
            print("Estoque já inicializado — nada a fazer.")
            return

        service = StockService(db)
        variantes = db.query(ProductVariant).all()
        criados = 0

        for v in variantes:
            produto = v.produto
            if produto.tipo_produto == TipoProduto.DROPSHIPPING:
                item = service.create_item(
                    v.id, OrigemEstoque.DROPSHIPPING, produto.fornecedor_id, estoque_minimo=5
                )
                service.entrada(item.id, 100, "Estoque do fornecedor (dropship)", None)
            else:
                item = service.create_item(v.id, OrigemEstoque.FISICO, None, estoque_minimo=5)
                qtd = QUANTIDADES.get(v.sku, 10)
                if qtd > 0:
                    service.entrada(item.id, qtd, "Entrada inicial (seed)", None)
            criados += 1

        print(f"Estoque inicializado para {criados} variantes.")


if __name__ == "__main__":
    seed_stock()
