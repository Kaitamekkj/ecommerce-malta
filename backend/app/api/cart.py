from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.cart import (
    AddItemIn,
    CartOut,
    CouponApplyIn,
    ShippingIn,
    UpdateItemIn,
)
from app.services.cart_service import CartError, CartService

router = APIRouter(prefix="/carrinho", tags=["carrinho"])


def _catch(fn):
    try:
        return fn()
    except CartError as e:
        raise HTTPException(e.status_code, e.message)


def _summary(db: Session, user: User) -> CartOut:
    service = CartService(db)
    return service.build_summary(service.get_or_create(user))


@router.get("", response_model=CartOut)
def get_cart(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _summary(db, user)


@router.post("/itens", response_model=CartOut, status_code=status.HTTP_201_CREATED)
def add_item(body: AddItemIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cart = _catch(lambda: CartService(db).add_item(user, body.variante_id, body.quantidade))
    return CartService(db).build_summary(cart)


@router.put("/itens/{variante_id}", response_model=CartOut)
def update_item(
    variante_id: int,
    body: UpdateItemIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cart = _catch(lambda: CartService(db).update_item(user, variante_id, body.quantidade))
    return CartService(db).build_summary(cart)


@router.delete("/itens/{variante_id}", response_model=CartOut)
def remove_item(
    variante_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    cart = CartService(db).remove_item(user, variante_id)
    return CartService(db).build_summary(cart)


@router.delete("", response_model=CartOut)
def clear_cart(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cart = CartService(db).clear(user)
    return CartService(db).build_summary(cart)


@router.post("/cupom", response_model=CartOut)
def apply_coupon(
    body: CouponApplyIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    cart = _catch(lambda: CartService(db).apply_coupon(user, body.codigo))
    return CartService(db).build_summary(cart)


@router.delete("/cupom", response_model=CartOut)
def remove_coupon(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cart = CartService(db).remove_coupon(user)
    return CartService(db).build_summary(cart)


@router.post("/frete", response_model=CartOut)
def set_shipping(
    body: ShippingIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    cart = CartService(db).set_shipping_cep(user, body.cep)
    return CartService(db).build_summary(cart)
