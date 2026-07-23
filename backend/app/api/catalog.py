from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import require_roles
from app.models.user import UserTipo
from app.repositories.catalog_repository import (
    BrandRepository,
    CategoryRepository,
    SupplierRepository,
)
from app.models.catalog import Brand, Category, Supplier
from app.schemas.catalog import (
    BrandIn,
    BrandOut,
    CategoryIn,
    CategoryOut,
    ImageIn,
    ImageOut,
    ProductIn,
    ProductListResponse,
    ProductOut,
    SupplierIn,
    SupplierOut,
    VariantIn,
    VariantOut,
)
from app.schemas.dashboard import DashboardOut
from app.services.dashboard_service import DashboardService
from app.services.product_service import CatalogError, ProductService

router = APIRouter(tags=["catalogo"])

staff_only = Depends(require_roles(UserTipo.ADMIN, UserTipo.FUNCIONARIO))


def _catch(fn):
    try:
        return fn()
    except CatalogError as e:
        raise HTTPException(e.status_code, e.message)


# ---------- vitrine pública ----------

@router.get("/produtos", response_model=ProductListResponse)
def list_produtos(
    q: str | None = None,
    categoria: str | None = None,
    marca: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=60),
    db: Session = Depends(get_db),
):
    service = ProductService(db)
    products, total = service.products.search(
        q=q,
        categoria_slug=categoria,
        marca_slug=marca,
        somente_ativos=True,
        page=page,
        page_size=page_size,
    )
    return ProductListResponse(
        items=[service.to_list_item(p) for p in products],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/produtos/{slug}", response_model=ProductOut)
def get_produto(slug: str, db: Session = Depends(get_db)):
    product = ProductService(db).products.get_by_slug(slug)
    if not product or not product.ativo:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Produto não encontrado")
    return product


@router.get("/categorias", response_model=list[CategoryOut])
def list_categorias(db: Session = Depends(get_db)):
    return CategoryRepository(db).list_all()


@router.get("/marcas", response_model=list[BrandOut])
def list_marcas(db: Session = Depends(get_db)):
    return BrandRepository(db).list_all()


# ---------- administração (admin/funcionário) ----------

@router.get("/admin/dashboard", response_model=DashboardOut, dependencies=[staff_only])
def dashboard(db: Session = Depends(get_db)):
    return DashboardService(db).resumo()


@router.get("/admin/produtos", response_model=ProductListResponse, dependencies=[staff_only])
def list_produtos_admin(
    q: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    service = ProductService(db)
    products, total = service.products.search(
        q=q,
        categoria_slug=None,
        marca_slug=None,
        somente_ativos=False,
        page=page,
        page_size=page_size,
    )
    return ProductListResponse(
        items=[service.to_list_item(p) for p in products],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/admin/produtos/{product_id}", response_model=ProductOut, dependencies=[staff_only])
def get_produto_admin(product_id: int, db: Session = Depends(get_db)):
    product = ProductService(db).products.get_full(product_id)
    if not product:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Produto não encontrado")
    return product


@router.post(
    "/admin/produtos",
    response_model=ProductOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[staff_only],
)
def create_produto(body: ProductIn, db: Session = Depends(get_db)):
    service = ProductService(db)
    product = _catch(lambda: service.create_product(body))
    return service.products.get_full(product.id)


@router.put("/admin/produtos/{product_id}", response_model=ProductOut, dependencies=[staff_only])
def update_produto(product_id: int, body: ProductIn, db: Session = Depends(get_db)):
    return _catch(lambda: ProductService(db).update_product(product_id, body))


@router.delete(
    "/admin/produtos/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[staff_only],
)
def delete_produto(product_id: int, db: Session = Depends(get_db)):
    _catch(lambda: ProductService(db).delete_product(product_id))


@router.post(
    "/admin/produtos/{product_id}/variantes",
    response_model=VariantOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[staff_only],
)
def create_variante(product_id: int, body: VariantIn, db: Session = Depends(get_db)):
    return _catch(lambda: ProductService(db).add_variant(product_id, body))


@router.put("/admin/variantes/{variant_id}", response_model=VariantOut, dependencies=[staff_only])
def update_variante(variant_id: int, body: VariantIn, db: Session = Depends(get_db)):
    return _catch(lambda: ProductService(db).update_variant(variant_id, body))


@router.delete(
    "/admin/variantes/{variant_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[staff_only],
)
def delete_variante(variant_id: int, db: Session = Depends(get_db)):
    _catch(lambda: ProductService(db).delete_variant(variant_id))


@router.post(
    "/admin/produtos/{product_id}/imagens",
    response_model=ImageOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[staff_only],
)
def create_imagem(product_id: int, body: ImageIn, db: Session = Depends(get_db)):
    return _catch(lambda: ProductService(db).add_image(product_id, body))


@router.delete(
    "/admin/imagens/{image_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[staff_only],
)
def delete_imagem(image_id: int, db: Session = Depends(get_db)):
    _catch(lambda: ProductService(db).delete_image(image_id))


@router.post(
    "/admin/categorias",
    response_model=CategoryOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[staff_only],
)
def create_categoria(body: CategoryIn, db: Session = Depends(get_db)):
    repo = CategoryRepository(db)
    if repo.get_by_slug(body.slug):
        raise HTTPException(status.HTTP_409_CONFLICT, "Slug já em uso")
    return repo.add(Category(**body.model_dump()))


@router.post(
    "/admin/marcas",
    response_model=BrandOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[staff_only],
)
def create_marca(body: BrandIn, db: Session = Depends(get_db)):
    repo = BrandRepository(db)
    if repo.get_by_slug(body.slug):
        raise HTTPException(status.HTTP_409_CONFLICT, "Slug já em uso")
    return repo.add(Brand(**body.model_dump()))


@router.get("/admin/fornecedores", response_model=list[SupplierOut], dependencies=[staff_only])
def list_fornecedores(db: Session = Depends(get_db)):
    return SupplierRepository(db).list_all()


@router.post(
    "/admin/fornecedores",
    response_model=SupplierOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[staff_only],
)
def create_fornecedor(body: SupplierIn, db: Session = Depends(get_db)):
    return SupplierRepository(db).add(Supplier(**body.model_dump()))
