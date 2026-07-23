# Sistema Omnichannel de E-commerce

Plataforma própria de e-commerce que unifica estoque físico, dropshipping, painel administrativo, controle financeiro e gestão de pedidos.

**Stack:** React + TypeScript · Python + FastAPI · PostgreSQL · Docker · AWS

## Rodando localmente (FASE 1)

Pré-requisito: Docker Desktop instalado e rodando.

```bash
docker compose up --build
```

| Serviço    | URL                        |
|------------|----------------------------|
| Frontend   | http://localhost:5173      |
| API        | http://localhost:8001      |
| API Docs   | http://localhost:8001/docs |
| PostgreSQL | localhost:5433             |

> As portas 8001/5433 no host evitam conflito com outros projetos Docker (ex.: um serviço já usando 8000/5432). Dentro da rede do Compose, os serviços usam as portas padrão.

A primeira tela mostra o status da API e do banco de dados (health check).

## Rodando sem Docker

**Backend:**

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
uvicorn main:app --reload
```

Requer um PostgreSQL local — ajuste `DATABASE_URL` (veja `.env.example`).

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

## Estrutura do projeto

```
├── backend/          # API FastAPI (Clean Architecture: api, services, repositories, models)
├── frontend/         # React + TypeScript (Vite)
├── mobile/           # App React Native (Expo) — mesmo backend
├── database/         # Migrations, seeds, diagramas
├── infrastructure/   # Terraform, GitHub Actions
├── docs/             # Roadmap, ADRs, documentação
├── docker/           # Configurações Docker adicionais
└── scripts/          # Scripts utilitários
```

O app mobile tem instruções próprias em [mobile/README.md](mobile/README.md).

## Documentação

- [Roadmap de desenvolvimento](docs/roadmap.md)
- [Decisões de arquitetura (ADRs)](docs/adr/)
