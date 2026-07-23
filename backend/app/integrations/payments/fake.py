import secrets

from app.integrations.payments.base import ChargeResult, PaymentProvider
from app.models.order import MetodoPagamento, PaymentStatus


class FakePaymentProvider(PaymentProvider):
    """PSP simulado, sem chamadas externas.

    - PIX e boleto nascem PENDENTE com um código fake; a confirmação vem
      depois via /webhooks/pagamento (simulado por endpoint de dev).
    - Cartão resolve na hora: último dígito par -> APROVADO, ímpar -> RECUSADO.
      Cartão vazio/curto -> RECUSADO. Regra determinística para testar os
      três caminhos sem depender de sorte.
    """

    def criar_cobranca(
        self,
        *,
        external_ref: str,
        metodo: MetodoPagamento,
        valor_centavos: int,
        cartao: dict | None = None,
    ) -> ChargeResult:
        if metodo == MetodoPagamento.PIX:
            return ChargeResult(
                status=PaymentStatus.PENDENTE,
                pix_copia_cola=f"00020126FAKE{secrets.token_hex(16)}5204000053039865802BR",
                expira_minutos=30,
            )
        if metodo == MetodoPagamento.BOLETO:
            return ChargeResult(
                status=PaymentStatus.PENDENTE,
                boleto_linha_digitavel=_linha_boleto(),
                expira_minutos=60 * 24 * 3,
            )
        # cartão
        numero = "".join(filter(str.isdigit, (cartao or {}).get("numero", "")))
        if len(numero) < 13:
            return ChargeResult(status=PaymentStatus.RECUSADO)
        aprovado = int(numero[-1]) % 2 == 0
        return ChargeResult(
            status=PaymentStatus.APROVADO if aprovado else PaymentStatus.RECUSADO
        )


def _linha_boleto() -> str:
    blocos = [str(secrets.randbelow(10**5)).zfill(5) for _ in range(9)]
    return ".".join(blocos)[:54]
