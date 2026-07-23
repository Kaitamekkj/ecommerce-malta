"""Cálculo de frete — STUB.

Regra provisória até a integração real (Correios/Jadlog, §14 da spec):
frete grátis acima de um limite, senão taxa fixa. Nenhuma chamada externa.
A interface (calcular) é o ponto de troca para o cálculo real por CEP/peso.
"""

FRETE_GRATIS_ACIMA_CENTAVOS = 29900  # R$ 299,00
FRETE_FIXO_CENTAVOS = 1990  # R$ 19,90


class ShippingService:
    def calcular(self, subtotal_centavos: int, cep: str | None) -> int:
        if subtotal_centavos <= 0:
            return 0
        if subtotal_centavos >= FRETE_GRATIS_ACIMA_CENTAVOS:
            return 0
        return FRETE_FIXO_CENTAVOS
