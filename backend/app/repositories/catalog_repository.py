from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.catalog import Brand, Category, Product, ProductVariant, Supplier


class CrudRepository:
    model: type

    def __init__(self, db: Session):
        self.db = db

    def get(self, obj_id: int):
        return self.db.get(self.model, obj_id)

    def list_all(self):
        return list(self.db.scalars(select(self.model).order_by(self.model.id)))

    def add(self, obj):
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def save(self):
        self.db.commit()

    def delete(self, obj):
        self.db.delete(obj)
        self.db.commit()


class CategoryRepository(CrudRepository):
    model = Category

    def get_by_slug(self, slug: str) -> Category | None:
        return self.db.scalar(select(Category).where(Category.slug == slug))


class BrandRepository(CrudRepository):
    model = Brand

    def get_by_slug(self, slug: str) -> Brand | None:
        return self.db.scalar(select(Brand).where(Brand.slug == slug))


class SupplierRepository(CrudRepository):
    model = Supplier


class ProductRepository(CrudRepository):
    model = Product

    def get_full(self, product_id: int) -> Product | None:
        return self.db.scalar(
            select(Product)
            .options(
                selectinload(Product.variantes),
                selectinload(Product.imagens),
                selectinload(Product.categoria),
                selectinload(Product.marca),
                selectinload(Product.fornecedor),
            )
            .where(Product.id == product_id)
        )

    def get_by_slug(self, slug: str) -> Product | None:
        return self.db.scalar(
            select(Product)
            .options(
                selectinload(Product.variantes),
                selectinload(Product.imagens),
                selectinload(Product.categoria),
                selectinload(Product.marca),
                selectinload(Product.fornecedor),
            )
            .where(Product.slug == slug)
        )

    def get_variant_by_sku(self, sku: str) -> ProductVariant | None:
        return self.db.scalar(select(ProductVariant).where(ProductVariant.sku == sku))

    def search(
        self,
        *,
        q: str | None,
        categoria_slug: str | None,
        marca_slug: str | None,
        somente_ativos: bool,
        page: int,
        page_size: int,
    ) -> tuple[list[Product], int]:
        query = select(Product).options(
            selectinload(Product.variantes),
            selectinload(Product.imagens),
            selectinload(Product.categoria),
            selectinload(Product.marca),
        )
        if somente_ativos:
            query = query.where(Product.ativo.is_(True))
        if q:
            query = query.where(Product.nome.ilike(f"%{q}%"))
        if categoria_slug:
            query = query.join(Product.categoria).where(Category.slug == categoria_slug)
        if marca_slug:
            query = query.join(Product.marca).where(Brand.slug == marca_slug)

        total = self.db.scalar(select(func.count()).select_from(query.subquery())) or 0
        rows = self.db.scalars(
            query.order_by(Product.created_at.desc(), Product.id.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return list(rows), total
