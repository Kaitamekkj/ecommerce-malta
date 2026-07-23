import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.integrations.payments.base import PaymentProvider
from app.integrations.payments.fake import FakePaymentProvider
from app.models.order import MetodoPagamento, Order, Payment, PaymentStatus


class PaymentError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class PaymentService:
    """Registra pagamentos e conversa com o PSP (fake por ora — ADR-0004).
    Não conhece a lógica de pedido/estoque; o orquestrador (OrderService /
    endpoint de webhook) reage às mudanças de status.
    """

    def __init__(self, db: Session, provider: PaymentProvider | None = None):
        self.db = db
        self.provider = provider or FakePaymentProvider()

    def criar_cobranca(
        self, order: Order, metodo: MetodoPagamento, cartao: dict | None
    ) -> Payment:
        external_ref = secrets.token_urlsafe(24)
        result = self.provider.criar_cobranca(
            external_ref=external_ref,
            metodo=metodo,
            valor_centavos=order.total_centavos,
            cartao=cartao,
        )
        expira_em = None
        if result.expira_minutos:
            expira_em = datetime.now(timezone.utc) + timedelta(minutes=result.expira_minutos)

        payment = Payment(
            pedido_id=order.id,
            metodo=metodo,
            status=result.status,
            valor_centavos=order.total_centavos,
            external_ref=external_ref,
            pix_copia_cola=result.pix_copia_cola,
            boleto_linha_digitavel=result.boleto_linha_digitavel,
            expira_em=expira_em,
        )
        if result.status == PaymentStatus.APROVADO:
            payment.pago_em = datetime.now(timezone.utc)
        self.db.add(payment)
        self.db.commit()
        self.db.refresh(payment)
        return payment

    def get_by_ref(self, external_ref: str) -> Payment | None:
        return self.db.scalar(select(Payment).where(Payment.external_ref == external_ref))

    def estornar(self, payment: Payment) -> None:
        """Marca o pagamento como estornado. No fake não há chamada externa;
        com o Mercado Pago real, aqui entraria a API de reembolso."""
        if payment.status == PaymentStatus.APROVADO:
            payment.status = PaymentStatus.ESTORNADO
            self.db.commit()

    def registrar_evento(
        self, external_ref: str, novo_status: PaymentStatus
    ) -> tuple[Payment, bool]:
        """Aplica um evento do PSP de forma idempotente.

        Retorna (pagamento, mudou). 'mudou' é False se o pagamento já não
        estava mais PENDENTE — garante que reprocessar o mesmo webhook não
        confirma o pedido duas vezes.
        """
        payment = self.get_by_ref(external_ref)
        if not payment:
            raise PaymentError("Pagamento não encontrado", status_code=404)
        if payment.status != PaymentStatus.PENDENTE:
            return payment, False
        payment.status = novo_status
        if novo_status == PaymentStatus.APROVADO:
            payment.pago_em = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(payment)
        return payment, True
