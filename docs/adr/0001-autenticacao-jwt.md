# ADR-0001: Autenticação com JWT próprio (não Cognito)

**Status:** Proposto
**Data:** 2026-07-23

## Contexto

A FASE 2 prevê JWT + refresh token próprios; a FASE 11 lista Cognito. Construir um e migrar para o outro é retrabalho. É preciso escolher antes da M2.

## Decisão

Implementar autenticação própria: JWT de acesso (curta duração) + refresh token (rotacionado), hash de senha com bcrypt/argon2, papéis (admin, cliente, funcionário) como claims.

## Justificativa

- O projeto é também portfólio — auth própria demonstra domínio do mecanismo; Cognito o esconde.
- Independência de provedor (a spec já prevê múltiplas integrações).
- Cognito pode ser revisitado se compliance exigir (MFA gerenciado, federação social).

## Consequências

- Responsabilidade total por segurança: rate limiting no login, rotação de refresh tokens, revogação, expiração curta do access token.
- Recuperação de senha e verificação de e-mail precisam ser construídas (via NotificationService).
