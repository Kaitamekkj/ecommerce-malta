from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.models.order import PaymentStatus
from app.models.user import User, UserTipo
from app.schemas.order import (
    CheckoutIn,
    EnviarIn,
    MotivoIn,
    OrderAdminItem,
    OrderListItem,
    OrderOut,
    SimularIn,
    WebhookIn,
)
from app.services.order_service import OrderError, OrderService
from app.services.payment_service import PaymentError, PaymentService

router = APIRouter(tags=["pedidos"])

staff = Depends(require_roles(UserTipo.ADMIN, UserTipo.FUNCIONARIO))


def _catch(fn, *errors):
    try:
        return fn()
    except errors as e:  # type: ignore[misc]
        raise HTTPException(e.status_code, e.message)


@router.post("/checkout", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def checkout(body: CheckoutIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cartao = body.cartao.model_dump() if body.cartao else None
    return _catch(
        lambda: OrderService(db).checkout(user, body.endereco_id, body.metodo, cartao),
        OrderError,
    )


@router.get("/pedidos", response_model=list[OrderListItem])
def list_pedidos(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return OrderService(db).list_for_user(user)


@router.get("/pedidos/{order_id}", response_model=OrderOut)
def get_pedido(order_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _catch(lambda: OrderService(db).get_for_user(user, order_id), OrderError)


def _processar(db: Session, external_ref: str, novo_status: PaymentStatus):
    payment_service = PaymentService(db)
    payment, mudou = payment_service.registrar_evento(external_ref, novo_status)
    if mudou:
        order_service = OrderService(db)
        if novo_status == PaymentStatus.APROVADO:
            order_service.confirmar_pagamento(payment.pedido_id)
        elif novo_status in (PaymentStatus.RECUSADO, PaymentStatus.EXPIRADO):
            order_service.falhar_pagamento(payment.pedido_id)
    return payment


@router.post("/webhooks/pagamento", status_code=status.HTTP_200_OK)
def webhook_pagamento(body: WebhookIn, db: Session = Depends(get_db)):
    """Recebe eventos do PSP. Idempotente. No fake, é chamado pelo endpoint
    de simulação; com o Mercado Pago real, seria chamado pelo próprio PSP
    (com verificação de assinatura adicionada aqui)."""
    _catch(lambda: _processar(db, body.external_ref, body.status), PaymentError)
    return {"ok": True}


@router.post("/pedidos/{order_id}/simular-pagamento", response_model=OrderOut)
def simular_pagamento(
    order_id: int,
    body: SimularIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """DEV: dispara o webhook como se o cliente tivesse pago (ou o pagamento
    falhado). Substitui o passo que, na vida real, o banco/PSP faria."""
    order = _catch(lambda: OrderService(db).get_for_user(user, order_id), OrderError)
    if not order.pagamento:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Pedido sem pagamento")
    novo = PaymentStatus.APROVADO if body.aprovar else PaymentStatus.RECUSADO
    _catch(lambda: _processar(db, order.pagamento.external_ref, novo), PaymentError)
    return OrderService(db).get_for_user(user, order_id)


@router.post("/pedidos/{order_id}/cancelar", response_model=OrderOut)
def cancelar_pedido(
    order_id: int,
    body: MotivoIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Cliente cancela o próprio pedido (enquanto pago / em separação)."""
    return _catch(
        lambda: OrderService(db).cancelar_como_cliente(user, order_id, body.motivo), OrderError
    )


# ---------- gestão de pedidos (staff) ----------

@router.get("/admin/pedidos", response_model=list[OrderAdminItem], dependencies=[staff])
def list_admin_pedidos(db: Session = Depends(get_db)):
    return OrderService(db).list_all()


@router.get("/admin/pedidos/{order_id}", response_model=OrderOut, dependencies=[staff])
def get_admin_pedido(order_id: int, db: Session = Depends(get_db)):
    return _catch(lambda: OrderService(db).get_full(order_id), OrderError)


@router.post("/admin/pedidos/{order_id}/separar", response_model=OrderOut, dependencies=[staff])
def separar(order_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _catch(lambda: OrderService(db).separar(order_id, user.id), OrderError)


@router.post("/admin/pedidos/{order_id}/enviar", response_model=OrderOut, dependencies=[staff])
def enviar(
    order_id: int, body: EnviarIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return _catch(
        lambda: OrderService(db).enviar(order_id, body.codigo_rastreio, body.transportadora, user.id),
        OrderError,
    )


@router.post("/admin/pedidos/{order_id}/entregar", response_model=OrderOut, dependencies=[staff])
def entregar(order_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _catch(lambda: OrderService(db).entregar(order_id, user.id), OrderError)


@router.post("/admin/pedidos/{order_id}/cancelar", response_model=OrderOut, dependencies=[staff])
def admin_cancelar(
    order_id: int, body: MotivoIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return _catch(lambda: OrderService(db).cancelar(order_id, body.motivo, user.id), OrderError)


@router.post("/admin/pedidos/{order_id}/devolver", response_model=OrderOut, dependencies=[staff])
def devolver(
    order_id: int, body: MotivoIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return _catch(lambda: OrderService(db).devolver(order_id, body.motivo, user.id), OrderError)
