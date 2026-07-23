# ADR-0004: PSP de pagamentos — Mercado Pago primeiro

**Status:** Proposto
**Data:** 2026-07-23

## Contexto

A M7 exige PIX, cartão e boleto. A spec lista Mercado Pago, Stripe e PagSeguro como integrações. É preciso escolher o primeiro PSP e proteger o código contra troca futura.

## Decisão

- **Mercado Pago** como primeiro PSP: cobre PIX + cartão + boleto nativamente no Brasil em uma única integração, com sandbox razoável.
- Toda comunicação com o PSP isolada atrás de `PaymentService` (interface própria: criar cobrança, consultar status, processar webhook, reembolsar). Stripe/PagSeguro entram depois como implementações adicionais.
- **Spike obrigatório antes da M7** (durante M3): validar sandbox, fluxo de webhook e idempotência com código descartável.

## Consequências

- Webhooks precisam de verificação de assinatura e idempotência (tabela de eventos processados).
- Reconciliação de status (pago, expirado, estornado) é responsabilidade nossa, dirigida por eventos do PSP.
