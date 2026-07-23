from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.models.user import User, UserTipo
from app.schemas.customer import (
    AddressIn,
    AddressOut,
    CashbackAdminIn,
    CashbackEntryOut,
    CashbackSummary,
    CouponIn,
    CouponOut,
    CouponValidation,
    FavoriteOut,
    FavoriteToggle,
    PasswordChange,
    ProfileUpdate,
)
from app.schemas.user import UserOut
from app.services.customer_service import CouponService, CustomerError, CustomerService
from app.services.product_service import ProductService

router = APIRouter(tags=["conta"])

staff_only = Depends(require_roles(UserTipo.ADMIN, UserTipo.FUNCIONARIO))
admin_only = Depends(require_roles(UserTipo.ADMIN))


def _catch(fn):
    try:
        return fn()
    except CustomerError as e:
        raise HTTPException(e.status_code, e.message)


# ---------- perfil ----------

@router.put("/conta/perfil", response_model=UserOut)
def update_perfil(
    body: ProfileUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return CustomerService(db).update_profile(user, body)


@router.put("/conta/senha", status_code=status.HTTP_204_NO_CONTENT)
def change_senha(
    body: PasswordChange,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _catch(lambda: CustomerService(db).change_password(user, body))


# ---------- endereços ----------

@router.get("/conta/enderecos", response_model=list[AddressOut])
def list_enderecos(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return CustomerService(db).list_addresses(user)


@router.post("/conta/enderecos", response_model=AddressOut, status_code=status.HTTP_201_CREATED)
def create_endereco(
    body: AddressIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _catch(lambda: CustomerService(db).create_address(user, body))


@router.put("/conta/enderecos/{address_id}", response_model=AddressOut)
def update_endereco(
    address_id: int,
    body: AddressIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _catch(lambda: CustomerService(db).update_address(user, address_id, body))


@router.delete("/conta/enderecos/{address_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_endereco(
    address_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _catch(lambda: CustomerService(db).delete_address(user, address_id))


# ---------- favoritos ----------

@router.get("/conta/favoritos", response_model=list[FavoriteOut])
def list_favoritos(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    favorites = CustomerService(db).list_favorites(user)
    return [
        FavoriteOut(produto=ProductService.to_list_item(f.produto), created_at=f.created_at)
        for f in favorites
    ]


@router.get("/conta/favoritos/ids", response_model=list[int])
def list_favorito_ids(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return CustomerService(db).favorite_ids(user)


@router.post("/conta/favoritos")
def toggle_favorito(
    body: FavoriteToggle,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    favoritado = _catch(lambda: CustomerService(db).toggle_favorite(user, body.produto_id))
    return {"produto_id": body.produto_id, "favoritado": favoritado}


# ---------- cashback ----------

@router.get("/conta/cashback", response_model=CashbackSummary)
def get_cashback(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    service = CustomerService(db)
    return CashbackSummary(
        saldo_centavos=service.cashback_balance(user),
        lancamentos=service.cashback_entries(user),
    )


@router.post(
    "/admin/cashback",
    response_model=CashbackEntryOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[admin_only],
)
def add_cashback(body: CashbackAdminIn, db: Session = Depends(get_db)):
    return _catch(
        lambda: CustomerService(db).add_cashback(body.user_id, body.valor_centavos, body.descricao)
    )


# ---------- cupons ----------

@router.get("/cupons/validar", response_model=CouponValidation)
def validar_cupom(
    codigo: str,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    coupon, motivo = CouponService(db).validate(codigo)
    if coupon is None or motivo is not None:
        return CouponValidation(codigo=codigo.upper(), valido=False, motivo=motivo)
    return CouponValidation(
        codigo=coupon.codigo,
        valido=True,
        tipo=coupon.tipo,
        valor=coupon.valor,
        valor_minimo_centavos=coupon.valor_minimo_centavos,
    )


@router.get("/admin/cupons", response_model=list[CouponOut], dependencies=[staff_only])
def list_cupons(db: Session = Depends(get_db)):
    return CouponService(db).list_all()


@router.post(
    "/admin/cupons",
    response_model=CouponOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[staff_only],
)
def create_cupom(body: CouponIn, db: Session = Depends(get_db)):
    return _catch(lambda: CouponService(db).create(body))


@router.put("/admin/cupons/{coupon_id}", response_model=CouponOut, dependencies=[staff_only])
def update_cupom(coupon_id: int, body: CouponIn, db: Session = Depends(get_db)):
    return _catch(lambda: CouponService(db).update(coupon_id, body))


@router.delete(
    "/admin/cupons/{coupon_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[staff_only],
)
def delete_cupom(coupon_id: int, db: Session = Depends(get_db)):
    _catch(lambda: CouponService(db).delete(coupon_id))
