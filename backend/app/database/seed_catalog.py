"""Seed de catálogo para desenvolvimento.

Uso: docker compose exec backend python -m app.database.seed_catalog
"""
from datetime import datetime, timedelta, timezone

from app.database.session import SessionLocal
from app.models.catalog import (
    Brand,
    Category,
    Product,
    ProductImage,
    ProductVariant,
    Supplier,
    TipoProduto,
)


def seed_catalog() -> None:
    with SessionLocal() as db:
        if db.query(Product).count() > 0:
            print("Catálogo já possui produtos — nada a fazer.")
            return

        perfumes = Category(nome="Perfumes", slug="perfumes")
        maquiagem = Category(nome="Maquiagem", slug="maquiagem")
        acessorios = Category(nome="Acessórios", slug="acessorios")
        db.add_all([perfumes, maquiagem, acessorios])

        malta_gold = Brand(nome="Malta Gold", slug="malta-gold")
        aurea = Brand(nome="Áurea", slug="aurea")
        db.add_all([malta_gold, aurea])

        fornecedor = Supplier(
            nome="Distribuidora Aurum",
            email="contato@aurum.example.com",
            tempo_entrega_dias=7,
        )
        db.add(fornecedor)
        db.flush()

        agora = datetime.now(timezone.utc)

        def produto(nome, slug, cat, marca, desc, tipo=TipoProduto.FISICO, forn=None):
            p = Product(
                nome=nome,
                slug=slug,
                descricao=desc,
                categoria=cat,
                marca=marca,
                tipo_produto=tipo,
                fornecedor=forn,
            )
            db.add(p)
            return p

        p1 = produto(
            "Perfume Noite Dourada",
            "perfume-noite-dourada",
            perfumes,
            malta_gold,
            "Fragrância âmbar e baunilha com fundo amadeirado. Longa fixação.",
        )
        db.flush()
        db.add_all(
            [
                ProductVariant(
                    produto_id=p1.id,
                    sku="PERF-ND-50",
                    atributos={"volume": "50ml"},
                    preco_centavos=18990,
                    peso_gramas=280,
                ),
                ProductVariant(
                    produto_id=p1.id,
                    sku="PERF-ND-100",
                    atributos={"volume": "100ml"},
                    preco_centavos=28990,
                    preco_promocional_centavos=24990,
                    promocao_inicio=agora - timedelta(days=1),
                    promocao_fim=agora + timedelta(days=14),
                    peso_gramas=480,
                ),
                ProductImage(
                    produto_id=p1.id,
                    url="https://images.unsplash.com/photo-1592945403244-b3fbafd7f539?w=800&q=80&auto=format&fit=crop",
                    alt="Frasco de perfume dourado",
                ),
            ]
        )

        p2 = produto(
            "Batom Matte Império",
            "batom-matte-imperio",
            maquiagem,
            aurea,
            "Batom matte de alta cobertura, acabamento aveludado.",
        )
        db.flush()
        db.add_all(
            [
                ProductVariant(
                    produto_id=p2.id,
                    sku="BAT-IMP-RUBI",
                    atributos={"cor": "rubi"},
                    preco_centavos=4990,
                    peso_gramas=30,
                ),
                ProductVariant(
                    produto_id=p2.id,
                    sku="BAT-IMP-NUDE",
                    atributos={"cor": "nude"},
                    preco_centavos=4990,
                    peso_gramas=30,
                ),
                ProductVariant(
                    produto_id=p2.id,
                    sku="BAT-IMP-VINHO",
                    atributos={"cor": "vinho"},
                    preco_centavos=4990,
                    preco_promocional_centavos=3990,
                    promocao_inicio=agora - timedelta(days=2),
                    promocao_fim=agora + timedelta(days=5),
                    peso_gramas=30,
                ),
                ProductImage(
                    produto_id=p2.id,
                    url="https://images.unsplash.com/photo-1586495777744-4413f21062fa?w=800&q=80&auto=format&fit=crop",
                    alt="Batom matte",
                ),
            ]
        )

        p3 = produto(
            "Óculos Solar Firenze",
            "oculos-solar-firenze",
            acessorios,
            malta_gold,
            "Armação dourada com lentes polarizadas. Proteção UV400.",
            tipo=TipoProduto.DROPSHIPPING,
            forn=fornecedor,
        )
        db.flush()
        db.add_all(
            [
                ProductVariant(
                    produto_id=p3.id,
                    sku="OC-FIR-PRETO",
                    atributos={"cor": "preto"},
                    preco_centavos=15990,
                    peso_gramas=150,
                ),
                ProductVariant(
                    produto_id=p3.id,
                    sku="OC-FIR-TART",
                    atributos={"cor": "tartaruga"},
                    preco_centavos=15990,
                    peso_gramas=150,
                ),
                ProductImage(
                    produto_id=p3.id,
                    url="https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=800&q=80&auto=format&fit=crop",
                    alt="Óculos de sol dourado",
                ),
            ]
        )

        p4 = produto(
            "Paleta de Sombras Ouro Real",
            "paleta-sombras-ouro-real",
            maquiagem,
            aurea,
            "12 tons quentes entre matte e cintilante.",
        )
        db.flush()
        db.add_all(
            [
                ProductVariant(
                    produto_id=p4.id,
                    sku="PAL-OURO-12",
                    preco_centavos=8990,
                    peso_gramas=120,
                ),
                ProductImage(
                    produto_id=p4.id,
                    url="https://images.unsplash.com/photo-1512496015851-a90fb38ba796?w=800&q=80&auto=format&fit=crop",
                    alt="Paleta de sombras douradas",
                ),
            ]
        )

        db.commit()
        print("Catálogo de demonstração criado: 3 categorias, 2 marcas, 4 produtos, 8 variantes.")


if __name__ == "__main__":
    seed_catalog()
