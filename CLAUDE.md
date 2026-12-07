# StockGuard

Gestão de stock e encomendas que não vende o que não tem: decremento condicional atómico, transacções tudo-ou-nada, idempotência e testes de concorrência contra PostgreSQL real.

## Stack
Python 3.12 · FastAPI · PostgreSQL 16 · SQLAlchemy 2 + Alembic · pytest · Ruff · Pyright.

## Directórios
`backend/` · `scripts/` · `docs/` · `openspec/{changes,specs,config.yaml}`

## Comandos
- Testes: `pytest` (precisa de PostgreSQL: `docker compose up -d db`)
- Só concorrência: `pytest -m concurrency`
- Lint e tipos: `ruff check .` · `ruff format --check .` · `pyright`
- Migrations: `alembic upgrade head`
- Stack: `docker compose up --build` (db, migrate, api)
- Benchmark de estratégias: `python -m scripts.bench_strategies`

## Regras
- O stock só muda dentro de uma transacção que regista o movimento correspondente.
- Nunca "ler e depois escrever" para decidir se há stock; a decisão é atómica na base de dados.
- Testes de concorrência correm sempre contra PostgreSQL real, nunca SQLite.
- Métricas só medidas; o resto fica `TODO: medir`. Sem segredos no repo.
- Trabalhar neste repositório. Consultar a change activa em `openspec/changes/` e abrir `docs/briefing.md` apenas quando for preciso recuperar os objectivos originais.
