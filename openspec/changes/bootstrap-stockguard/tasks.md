# Tasks

## 1. Fundações do projecto

- [x] 1.1 Criar a estrutura `backend/app/{products,orders,db,api}`, `backend/tests/{unit,integration}`, `backend/migrations/`
- [x] 1.2 Confirmar versões e fixar em `backend/pyproject.toml`; verificar que `pip install -e backend[dev]` termina sem erros
- [x] 1.3 Implementar `Settings` (Pydantic) com `DEMO_MODE`, `DATABASE_URL`; criar `.env.example`
- [x] 1.4 Configurar Ruff, Pyright (`strict`) e pytest; criar `GET /health`; verificar que `ruff check`, `pyright` e `pytest -m unit` passam

## 2. Base de dados e migrations

- [x] 2.1 Criar os modelos SQLAlchemy e a primeira migration Alembic (`products`, `orders`) com restrição única no SKU; verificar que `alembic upgrade head` e `alembic downgrade base` correm numa base de dados vazia
- [x] 2.2 Criar o script `seed` (produtos com stock inicial, incluindo um com stock=1 para teste de concorrência); verificar que corre duas vezes sem duplicar

## 3. Catálogo de produtos

- [x] 3.1 Implementar CRUD de produtos (listar, criar, obter por ID, atualizar); verificar com testes de `409` para SKU duplicado e `404` para produto inexistente
- [ ] 3.2 Escrever `docs/learn/01-catalogo-produtos.md`

## 4. Compra atômica

- [x] 4.1 Implementar `purchase()` com `SELECT ... FOR UPDATE`, verificação de stock, decremento e criação de pedido numa única transação; verificar com testes de stock suficiente e insuficiente
- [x] 4.2 Implementar endpoint `POST /orders` devolvendo `409` quando stock insuficiente; verificar com teste de integração
- [x] 4.3 Teste de concorrência: duas compras simultâneas do último item (stock=1) resultam em uma `201` e uma `409`; verificar com teste de integração

## 5. Operação

- [x] 5.1 Criar `Dockerfile` e `docker-compose.yml` (db, migrate, seed, api); verificar que `docker compose up --build` deixa `/health` em `200`
- [x] 5.2 Criar CI GitHub Actions (lint, typecheck, testes com `postgres:16`); verificar que corre verde num push de teste
- [x] 5.3 Escrever `README.md` (problema, diagrama, stack, como correr, como testar, variáveis, limitações conhecidas)
