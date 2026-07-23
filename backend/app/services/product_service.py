from sqlalchemy.orm import Session

from app.models.catalog import Product, ProductImage, ProductVariant
from app.repositories.catalog_repository import (
    BrandRepository,
    CategoryRepository,
    ProductRepository,
    SupplierRepository,
)
from app.schemas.catalog import ImageIn, ProductIn, ProductListItem, VariantIn


class CatalogError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class ProductService:
    def __init__(self, db: Session):
        self.db = db
        self.products = ProductRepository(db)
        self.categories = CategoryRepository(db)
        self.brands = BrandRepository(db)
        self.suppliers = SupplierRepository(db)

    def create_product(self, data: ProductIn) -> Product:
        self._validate_refs(data)
        if self.products.get_by_slug(data.slug):
            raise CatalogError("Slug já em uso", status_code=409)
        product = Product(**data.model_dump())
        return self.products.add(product)

    def update_product(self, product_id: int, data: ProductIn) -> Product:
        product = self.products.get_full(product_id)
        if not product:
            raise CatalogError("Produto não encontrado", status_code=404)
        existing = self.products.get_by_slug(data.slug)
        if existing and existing.id != product_id:
            raise CatalogError("Slug já em uso", status_code=409)
        self._validate_refs(data)
        for key, value in data.model_dump().items():
            setattr(product, key, value)
        self.products.save()
        return product

    def delete_product(self, product_id: int) -> None:
        product = self.products.get(product_id)
        if not product:
            raise CatalogError("Produto não encontrado", status_code=404)
        self.products.delete(product)

    def add_variant(self, product_id: int, data: VariantIn) -> ProductVariant:
        product = self.products.get_full(product_id)
        if not product:
            raise CatalogError("Produto não encontrado", status_code=404)
        existing = self.products.get_variant_by_sku(data.sku)
        if existing:
            raise CatalogError("SKU já em uso", status_code=409)
        variant = ProductVariant(produto_id=product_id, **data.model_dump())
        self.db.add(variant)
        self.db.commit()
        self.db.refresh(variant)
        return variant

    def update_variant(self, variant_id: int, data: VariantIn) -> ProductVariant:
        variant = self.db.get(ProductVariant, variant_id)
        if not variant:
            raise CatalogError("Variante não encontrada", status_code=404)
        existing = self.products.get_variant_by_sku(data.sku)
        if existing and existing.id != variant_id:
            raise CatalogError("SKU já em uso", status_code=409)
        for key, value in data.model_dump().items():
            setattr(variant, key, value)
        self.db.commit()
        self.db.refresh(variant)
        return variant

    def delete_variant(self, variant_id: int) -> None:
        variant = self.db.get(ProductVariant, variant_id)
        if not variant:
            raise CatalogError("Variante não encontrada", status_code=404)
        self.db.delete(variant)
        self.db.commit()

    def add_image(self, product_id: int, data: ImageIn) -> ProductImage:
        if not self.products.get(product_id):
            raise CatalogError("Produto não encontrado", status_code=404)
        image = ProductImage(produto_id=product_id, **data.model_dump())
        self.db.add(image)
        self.db.commit()
        self.db.refresh(image)
        return image

    def delete_image(self, image_id: int) -> None:
        image = self.db.get(ProductImage, image_id)
        if not image:
            raise CatalogError("Imagem não encontrada", status_code=404)
        self.db.delete(image)
        self.db.commit()

    def _validate_refs(self, data: ProductIn) -> None:
        if not self.categories.get(data.categoria_id):
            raise CatalogError("Categoria inexistente")
        if data.marca_id is not None and not self.brands.get(data.marca_id):
            raise CatalogError("Marca inexistente")
        if data.fornecedor_id is not None and not self.suppliers.get(data.fornecedor_id):
            raise CatalogError("Fornecedor inexistente")

    @staticmethod
    def to_list_item(product: Product) -> ProductListItem:
        ativas = [v for v in product.variantes if v.ativo]
        melhor = min(ativas, key=lambda v: v.preco_vigente_centavos, default=None)
        return ProductListItem(
            id=product.id,
            nome=product.nome,
            slug=product.slug,
            categoria=product.categoria,
            marca=product.marca,
            imagem=product.imagens[0].url if product.imagens else None,
            preco_centavos=melhor.preco_centavos if melhor else None,
            preco_vigente_centavos=melhor.preco_vigente_centavos if melhor else None,
            em_promocao=melhor.em_promocao if melhor else False,
        )
