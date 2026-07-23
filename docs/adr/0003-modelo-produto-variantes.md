# ADR-0003: Produto → Variantes → Estoque por origem

**Status:** Proposto
**Data:** 2026-07-23

## Contexto

A spec (seção 12) modela produto com `preco` e `estoque` únicos. Mas o diferencial do sistema é ser **omnichannel**: o mesmo catálogo atende estoque físico e dropshipping. Produtos reais têm variantes (tamanho/cor), cada uma com SKU próprio. Adicionar isso após carrinho/checkout/pedidos exige migração dolorosa.

## Decisão

Modelar em três níveis desde a M3:

```
Product (nome, descrição, categoria, marca, ativo)
  └── Variant (SKU, código de barras, preço, dimensões, peso, atributos ex. cor/tamanho)
        └── StockItem (origem: FISICO | DROPSHIP_<fornecedor>, quantidade, reservado)
```

- Produto simples = produto com uma única variante (caso degenerado, sem tela especial).
- Carrinho, pedidos e movimentações de estoque referenciam **variantes**, nunca o produto.
- Disponibilidade = soma das origens, com regra de prioridade (físico antes de dropship).

## Consequências

- M3 e M4 ficam um pouco maiores, mas M6–M8 e M10 não sofrem migração.
- A precedência físico vs. dropship vira regra de negócio explícita no StockService.
