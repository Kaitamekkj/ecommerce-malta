from abc import ABC, abstractmethod
from dataclasses import dataclass

from app.models.order import MetodoPagamento, PaymentStatus


@dataclass
class ChargeResult:
    """Resposta do PSP ao criar uma cobrança.

    status: PENDENTE para PIX/boleto (aguardam confirmação assíncrona),
    ou APROVADO/RECUSADO para cartão (resolvido na hora).
    """

    status: PaymentStatus
    pix_copia_cola: str | None = None
    boleto_linha_digitavel: str | None = None
    expira_minutos: int | None = None


class PaymentProvider(ABC):
    """Contrato do provedor de pagamento. O Mercado Pago (§14) será outra
    implementação desta mesma interface — ver ADR-0004."""

    @abstractmethod
    def criar_cobranca(
        self,
        *,
        external_ref: str,
        metodo: MetodoPagamento,
        valor_centavos: int,
        cartao: dict | None = None,
    ) -> ChargeResult:
        ...
