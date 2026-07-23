from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.models.user import User, UserTipo
from app.schemas.stock import (
    AdjustIn,
    MinimumIn,
    MovementIn,
    MovementOut,
    StockItemCreate,
    StockItemOut,
    VariantAvailability,
)
from app.services.stock_service import StockError, StockService

router = APIRouter(prefix="/admin/estoque", tags=["estoque"])

staff = Depends(require_roles(UserTipo.ADMIN, UserTipo.FUNCIONARIO))


def _catch(fn):
    try:
        return fn()
    except StockError as e:
        raise HTTPException(e.status_code, e.message)


@router.post("/itens", response_model=StockItemOut, status_code=status.HTTP_201_CREATED, dependencies=[staff])
def create_item(body: StockItemCreate, db: Session = Depends(get_db)):
    return _catch(
        lambda: StockService(db).create_item(
            body.variante_id, body.origem, body.fornecedor_id, body.estoque_minimo
        )
    )


@router.get("/variantes/{variante_id}/itens", response_model=list[StockItemOut], dependencies=[staff])
def list_items(variante_id: int, db: Session = Depends(get_db)):
    return StockService(db).list_by_variant(variante_id)


@router.get("/itens/{item_id}/historico", response_model=list[MovementOut], dependencies=[staff])
def item_history(item_id: int, db: Session = Depends(get_db)):
    return _catch(lambda: StockService(db).history(item_id))


@router.get("/alertas", response_model=list[StockItemOut], dependencies=[staff])
def low_stock(db: Session = Depends(get_db)):
    return StockService(db).low_stock()


@router.put("/itens/{item_id}/minimo", response_model=StockItemOut, dependencies=[staff])
def set_minimum(item_id: int, body: MinimumIn, db: Session = Depends(get_db)):
    return _catch(lambda: StockService(db).set_minimum(item_id, body.estoque_minimo))


@router.post("/itens/{item_id}/entrada", response_model=StockItemOut, dependencies=[staff])
def entrada(item_id: int, body: MovementIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _catch(lambda: StockService(db).entrada(item_id, body.quantidade, body.motivo, user.id))
    return StockService(db).get_item(item_id)


@router.post("/itens/{item_id}/saida", response_model=StockItemOut, dependencies=[staff])
def saida(item_id: int, body: MovementIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _catch(lambda: StockService(db).saida(item_id, body.quantidade, body.motivo, user.id))
    return StockService(db).get_item(item_id)


@router.post("/itens/{item_id}/reservar", response_model=StockItemOut, dependencies=[staff])
def reservar(item_id: int, body: MovementIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _catch(lambda: StockService(db).reservar(item_id, body.quantidade, body.motivo, user.id))
    return StockService(db).get_item(item_id)


@router.post("/itens/{item_id}/liberar", response_model=StockItemOut, dependencies=[staff])
def liberar(item_id: int, body: MovementIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _catch(lambda: StockService(db).liberar(item_id, body.quantidade, body.motivo, user.id))
    return StockService(db).get_item(item_id)


@router.post("/itens/{item_id}/inventario", response_model=StockItemOut, dependencies=[staff])
def inventario(item_id: int, body: AdjustIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _catch(lambda: StockService(db).ajuste(item_id, body.quantidade, body.motivo, user.id))
    return StockService(db).get_item(item_id)


# ---------- disponibilidade (pública) ----------

availability_router = APIRouter(tags=["estoque"])


@availability_router.get("/variantes/{variante_id}/disponibilidade", response_model=VariantAvailability)
def disponibilidade(variante_id: int, db: Session = Depends(get_db)):
    total, por_origem = StockService(db).disponibilidade(variante_id)
    return VariantAvailability(variante_id=variante_id, disponivel=total, por_origem=por_origem)
