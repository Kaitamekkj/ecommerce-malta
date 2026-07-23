# Identidade Visual — Malta

Extraída da logo oficial (círculo preto, anel de glitter dourado, assinatura "Malta" em néon quente, colmeia sutil ao fundo). Fonte da verdade em código: `frontend/src/styles/tokens.css`.

## Conceito

**Dark & gold premium.** Fundo sempre escuro; o dourado é raro e valioso — usado para ação primária, destaque e marca, nunca em grandes áreas.

## Paleta

| Papel | Token | Hex |
|---|---|---|
| Fundo | `--color-bg` | `#0b0b0f` |
| Superfície (cards) | `--color-surface` | `#15151b` |
| Superfície elevada | `--color-surface-2` | `#1e1e26` |
| Borda | `--color-border` | `#2b2b35` |
| **Dourado primário** | `--color-primary` | `#d9a93f` |
| Dourado hover | `--color-primary-hover` | `#e9bc55` |
| Dourado pressed | `--color-primary-active` | `#c1922f` |
| Texto sobre dourado | `--color-on-primary` | `#17120a` |
| Néon (glow da marca) | `--color-neon` | `#f7e27e` |
| Texto | `--color-text` | `#f2efe6` |
| Texto secundário | `--color-text-muted` | `#a49e8f` |
| Sucesso | `--color-success` | `#6fce8f` |
| Aviso | `--color-warning` | `#e9c35b` |
| Erro | `--color-error` | `#e4726f` |

## Tipografia

| Uso | Fonte | Regra |
|---|---|---|
| Assinatura da marca | **Great Vibes** (script) | Exclusiva para a palavra "Malta" na logo/hero. Nunca em títulos de seção, botões ou texto corrido. |
| Títulos | **Poppins** 500–700 | Headings, botões, navegação. |
| Corpo | **Inter** 400–600 | Texto, formulários, tabelas. |

Carregadas via Google Fonts em `frontend/index.html`.

## Efeitos

- **Glow dourado** (`--glow-gold`): reservado à marca e a um único destaque por tela (ex.: CTA principal). Glow em tudo = glow em nada.
- Cards escuros com borda `--color-border` + `--shadow-card`; cantos `--radius-lg`.
- O motivo de **colmeia (hexágonos)** pode aparecer como textura sutil de fundo (opacidade ≤ 5%) em heros e vitrines.

## Componente da logo

`frontend/src/components/Logo.tsx` — versão vetorial (SVG inline) que segue as fontes/cores da página. Para materiais externos (e-mail, redes), usar o arquivo original da logo, não o SVG.

## Acessibilidade

- Texto normal sempre em `--color-text` ou `--color-text-muted` sobre superfícies escuras (contraste AA garantido).
- Dourado `#d9a93f` sobre fundo escuro: ok para texto grande/botões; para texto pequeno usar `--color-neon` ou branco.
- Nunca texto dourado sobre superfície dourada.
