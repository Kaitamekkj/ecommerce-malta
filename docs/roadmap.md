# Roadmap de Desenvolvimento

Baseado na especificação v1.0, com ajustes de sequenciamento para reduzir retrabalho (dev solo).

## Mudanças em relação à ordem original das fases

1. **Deploy cedo (M1.5), não na FASE 11.** Um "walking skeleton" na AWS logo após a FASE 1 (RDS, EC2/ECS, CloudFront + S3, CI/CD) evita acumular código com premissas locais. Serviços avançados (SQS, SNS, Lambda) só quando uma fase precisar.
2. **Decisão JWT vs. Cognito antes da M2** — ver [ADR-0001](adr/0001-autenticacao-jwt.md).
3. **Variantes de produto e estoque multi-origem desde o início (M3–M4)** — ver [ADR-0003](adr/0003-modelo-produto-variantes.md). Migrar depois de carrinho/checkout/pedidos é caro.
4. **Spike de pagamentos cedo** (durante M3) — PIX/cartão/boleto via PSP é a integração de maior risco; validar sandbox/webhooks antes da M7.
5. **Testes e CI/CD são trilhas contínuas**, não fases finais.

## Trilhas transversais (sempre ativas)

| Trilha | Início | Significado |
|---|---|---|
| Testes | M1 | Unit + integração por feature; E2E após checkout; carga antes do go-live |
| CI/CD | M1 | GitHub Actions: lint → test → build → deploy. Pipeline verde = "pronto" |
| Observabilidade | M1.5 | Logs estruturados, CloudWatch, health checks |
| Segurança | M2 | Secrets fora do git, rate limiting no auth, scan de dependências |
| Dinheiro/locale | M3 | Centavos inteiros ([ADR-0002](adr/0002-representacao-monetaria.md)), modelo fiscal, BRL/PIX |

## Milestones

| # | Milestone | Fase | Depende de | Critério de saída | Tamanho |
|---|---|---|---|---|---|
| M0 | Fundações e decisões | — | — | Repo, ADRs escritos, estrutura definida | S |
| M1 | Esqueleto rodando | FASE 1 | M0 | `docker compose up` → React ↔ FastAPI ↔ Postgres; tela de health check | M |
| M1.5 | CI/CD | parte FASE 11 + §17 | M1 | GitHub Actions: testes + migrations + build a cada push; imagens publicadas no GHCR em release (ver [ci-cd.md](ci-cd.md)) | M |
| M2 | Auth e permissões | FASE 2 | M1 | Cadastro/login, JWT + refresh, guards admin/cliente/funcionário | M |
| M3 | Catálogo | FASE 3 | M2 | CRUD com **variantes**, categorias, marcas, imagens (S3), promoções, fornecedor | L |
| M4 | Estoque | FASE 4 | M3 | Estoque multi-origem (físico + dropship), movimentações, reservas, histórico | L |
| M5 | Clientes | FASE 5 | M2 | Perfis, endereços, favoritos, histórico, cupons, cashback | M |
| M6 | Carrinho | FASE 6 | M3, M5 | Quantidade, cupom, cotação de frete (stub), totais | M |
| M7 | Checkout e pagamentos | FASE 7 | M6 + spike | Pedido criado; PIX/cartão/boleto via PSP sandbox; webhook idempotente | XL |
| M8 | Ciclo do pedido | FASE 8 | M7, M4 | Separação → envio → entrega → cancelamento/troca/reembolso | L |
| M9 | Painel administrativo | FASE 9 | M3–M8 | Dashboard + gestão de todos os domínios (construir por seção conforme domínio fica pronto) | L |
| M10 | Dropshipping automático | FASE 10 | M4, M8 | Pedido automático no fornecedor, sync estoque/preço, rastreamento | XL |
| M11 | Hardening cloud | resto FASE 11 | conforme necessidade | SQS/SNS async, Lambda, Secrets Manager, backups/DR | L |
| M12 | App mobile | FASE 12 | API estável | React Native: navegar → carrinho → checkout → status | XL |

## Status de implementação

**Concluídas:** M1, M1.5, M2, M3, M4, M5, M6, M7, M8, M9, M10, M12 — plataforma
funcional de ponta a ponta (loja web + painel admin + app mobile) sobre um único
backend, com 85 testes e CI/CD. Pagamentos (M7) e dropshipping (M10) usam
provedores *fake* atrás de interfaces prontas para trocar pelos reais.

**Pendente:** M11 (hardening AWS — SQS/SNS, Lambda, Secrets Manager, deploy real),
que depende de conta AWS. O `deploy.yml` já publica as imagens; falta só o passo
de deploy no servidor.

## Caminho crítico

```
M1 → M2 → M3 → M4 → M6 → M7 → M8 → M10
```

- **M5** precisa só de M2 (paralelo a M3/M4)
- **M9** por seção, logo após cada domínio
- **M1.5** e trilhas transversais em paralelo
- **M12** por último (API estável e versionada)

**Nós de risco XL:** M7 (pagamentos) e M10 (dropshipping) — integrações externas pesadas. Mitigação: spike de pagamentos cedo e abstrações `PaymentService`/`SupplierService`.

**Primeira linha de chegada real: M8** — loja utilizável e no ar. Dropshipping e mobile são "fase 2 do negócio".

## Decisões registradas (ADRs)

1. [Autenticação: JWT próprio vs. Cognito](adr/0001-autenticacao-jwt.md)
2. [Representação monetária](adr/0002-representacao-monetaria.md)
3. [Modelo de produto com variantes](adr/0003-modelo-produto-variantes.md)
4. [PSP de pagamentos](adr/0004-psp-pagamentos.md)
5. [Infraestrutura assíncrona](adr/0005-infra-assincrona.md)
