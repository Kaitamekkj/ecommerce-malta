from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import require_roles
from app.models.user import UserTipo
from app.schemas.dropship import SupplierOrderOut, SyncResult
from app.services.dropship_service import DropshipService

router = APIRouter(prefix="/admin/dropshipping", tags=["dropshipping"])

staff = Depends(require_roles(UserTipo.ADMIN, UserTipo.FUNCIONARIO))


@router.get("/pedidos", response_model=list[SupplierOrderOut], dependencies=[staff])
def list_pedidos_fornecedor(db: Session = Depends(get_db)):
    return DropshipService(db).listar_pedidos_fornecedor()


@router.post("/sincronizar-estoque", response_model=SyncResult, dependencies=[staff])
def sincronizar_estoque(db: Session = Depends(get_db)):
    n = DropshipService(db).sincronizar_estoque()
    return SyncResult(atualizados=n, mensagem=f"{n} variante(s) com estoque atualizado")


@router.post("/sincronizar-precos", response_model=SyncResult, dependencies=[staff])
def sincronizar_precos(db: Session = Depends(get_db)):
    n = DropshipService(db).sincronizar_precos()
    return SyncResult(atualizados=n, mensagem=f"{n} variante(s) com preço atualizado")


@router.post("/sincronizar-rastreio", response_model=SyncResult, dependencies=[staff])
def sincronizar_rastreio(db: Session = Depends(get_db)):
    n = DropshipService(db).sincronizar_rastreio()
    return SyncResult(atualizados=n, mensagem=f"{n} pedido(s) ao fornecedor atualizados")
