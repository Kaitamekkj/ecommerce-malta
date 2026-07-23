# CI/CD

Automação em GitHub Actions (`.github/workflows/`).

## CI — `ci.yml`

Roda a cada **push** e **pull request** para `main`. Quatro jobs em paralelo:

| Job | O que faz |
|---|---|
| **backend** | Sobe um Postgres, instala `requirements.txt`, roda `alembic upgrade head` (valida as migrations no Postgres) e `pytest` (85 testes) |
| **frontend** | `npm ci` + `npm run build` (type-check com `tsc` + build de produção do Vite) |
| **mobile** | `npm ci` + `tsc --noEmit` (type-check do app Expo) |
| **docker-build** | Builda as imagens Docker de backend e frontend (só após backend e frontend passarem) |

O pipeline verde é a definição de "pronto para merge".

## CD — `deploy.yml`

Dispara em **tags de release** (`v*`) ou manualmente (`workflow_dispatch`).

- Builda e publica as imagens no **GitHub Container Registry** (`ghcr.io`) —
  não exige contas nem segredos externos, usa o `GITHUB_TOKEN`.
  - `ghcr.io/<owner>/malta-backend`
  - `ghcr.io/<owner>/malta-frontend` (build de produção: nginx servindo os
    estáticos + proxy `/api` → backend)
- O passo de **deploy no servidor** está como template comentado no fim do
  arquivo: habilite quando a infraestrutura da M11 existir, configurando os
  segredos `SSH_HOST` / `SSH_USER` / `SSH_KEY` (ou credenciais AWS/ECS).

### Publicar uma release

```bash
git tag v0.1.0
git push origin v0.1.0
```

## Imagens Docker

| Serviço | Dockerfile | Uso |
|---|---|---|
| Backend | `backend/Dockerfile` | dev e produção (uvicorn) |
| Frontend (dev) | `frontend/Dockerfile` | `docker compose` local (Vite dev server) |
| Frontend (prod) | `frontend/Dockerfile.prod` | imagem publicada (build estático + nginx) |

## Rodando os checks localmente

```bash
# backend
cd backend && pytest -q

# frontend
cd frontend && npm run build

# mobile
cd mobile && npx tsc --noEmit
```
