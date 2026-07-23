# ADR-0005: Processamento assíncrono — síncrono primeiro, SQS/SNS na M11

**Status:** Proposto
**Data:** 2026-07-23

## Contexto

E-mails, jobs de dropshipping e notificações pedem processamento assíncrono. Adotar SQS/SNS/Lambda desde o início adiciona complexidade operacional antes de existir volume que a justifique.

## Decisão

- M2–M8: processamento **síncrono** ou background tasks simples do FastAPI/worker local.
- `NotificationService` e jobs de dropshipping definidos **atrás de interfaces** desde o primeiro uso — o chamador enfileira uma intenção, não conhece o transporte.
- Na M11, trocar a implementação por SQS/SNS (+ Lambda onde couber) sem tocar nos chamadores.

## Consequências

- Nenhum código de domínio importa boto3 diretamente.
- Tarefas devem ser idempotentes desde já (serão reprocessáveis quando houver fila com retry).
