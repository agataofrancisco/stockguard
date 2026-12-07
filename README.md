# StockGuard

Sistema de gerenciamento de estoque com **compras atômicas**: quando dois clientes tentam comprar o último item ao mesmo tempo, apenas uma compra tem sucesso. Sem overselling.

## O problema

Uma loja tem 1 iPhone em estoque. Dois clientes tentam comprar ao mesmo tempo. Sem controle de concorrência, ambos leem "stock: 1", ambos concluem a compra, e a loja vende dois iPhones tendo apenas um.

## A solução

A compra usa **transação atômica** com `SELECT ... FOR UPDATE`:
1. Bloqueia a linha do produto no banco de dados.
2. Verifica se `stock >= quantity`.
3. Decrementa o stock.
4. Cria o pedido.
5. Commit.

Tudo numa única transação. Se duas requisições chegarem juntas, apenas uma vence; a outra recebe `409`.

## Stack

- Backend: Python 3.12, FastAPI, SQLAlchemy 2, psycopg 3, Alembic, Pydantic v2
- Base de dados: PostgreSQL 16
- Qualidade: Ruff, Pyright, pytest
- CI: GitHub Actions (lint, typecheck, testes contra PostgreSQL real)

## Como correr (demo, sem chaves)

```bash
cd stockguard

# Levantar base de dados, migrations, seed e API
docker compose up --build

# Acessar
# API:           http://localhost:8002
# Documentação:  http://localhost:8002/docs
# Health:        http://localhost:8002/health
```

## Como testar

```bash
cd backend
pytest -m unit                 # testes unitários
pytest -m integration          # integração contra PostgreSQL real
pytest -q                      # todos
```

O teste concorrente em `backend/tests/integration/test_atomic_purchase.py` executa duas compras simultâneas da última unidade contra PostgreSQL real. O resultado local e as limitações estão em [docs/case-study.md](docs/case-study.md).

## Variáveis de ambiente

Ver `backend/.env.example`.

| Variável | Padrão |
|---|---|
| `DEMO_MODE` | `true` |
| `DATABASE_URL` | `postgresql+psycopg://stockguard:stockguard@localhost:5432/stockguard` |

## Endpoints principais

| Método | Caminho | Descrição |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/products` | Listar produtos |
| POST | `/products` | Criar produto (SKU único) |
| GET | `/products/{id}` | Obter produto |
| PATCH | `/products/{id}` | Atualizar produto |
| POST | `/orders` | Compra atômica (201 ou 409) |
| GET | `/orders` | Listar pedidos |
| GET | `/orders/{id}` | Obter pedido |

## Limitações conhecidas

- Não há fila dedicada para grandes volumes (suficiente para o portefólio).
- Sem pagamentos reais, webhooks ou autenticação de usuários.

## Documentação

Este projeto segue as especificações OpenSpec em `openspec/changes/bootstrap-stockguard/`.
