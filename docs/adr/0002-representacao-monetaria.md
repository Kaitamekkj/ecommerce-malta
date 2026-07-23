# ADR-0002: Representação monetária em centavos inteiros

**Status:** Proposto
**Data:** 2026-07-23

## Contexto

Preços, frete, cupons, cashback e totais de pedido circulam por todo o sistema. Float causa erros de arredondamento; mudar a representação depois contamina todas as tabelas e APIs.

## Decisão

- Armazenar valores monetários como **inteiros em centavos** (`BIGINT`/`int`), ex.: R$ 19,90 → `1990`.
- Moeda única inicial: **BRL**. Campo `currency` reservado para expansão futura.
- Conversão para exibição só na borda (frontend / serializers).
- Percentuais (cupom, cashback) em basis points inteiros (ex.: 10% → `1000`) para evitar float também nas regras.

## Consequências

- Nunca usar `float` para dinheiro em nenhum ponto do código.
- Divisões (parcelamento, rateio de desconto por item) precisam de regra explícita de arredondamento e distribuição do resto.
