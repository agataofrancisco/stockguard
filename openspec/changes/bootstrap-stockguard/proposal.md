# Proposal

## Why

Uma loja de produtos eletrônicos vende itens com stock limitado. Quando dois clientes tentam comprar o último item ao mesmo tempo, o sistema pode vender duas unidades de algo que só tem uma — um problema de concorrência que causa prejuízo real. O StockGuard garante que a compra seja atômica: verificar stock, reservar e criar o pedido numa única transação, sem overselling.

Domínio fictício: loja de eletrônicos. Produtos com SKU, nome, preço e stock. Pedidos de compra com quantidade e status.

## What Changes

- Projecto novo em `projects/stockguard`: backend Python/FastAPI, PostgreSQL, migrations Alembic, scripts de seed.
- **Catálogo de produtos**: CRUD de produtos com SKU único, nome, preço, stock.
- **Compra atômica**: `POST /orders` bloqueia a linha do produto com `SELECT ... FOR UPDATE`, verifica se há stock suficiente, decrementa o stock e cria o pedido numa única transação. Se não houver stock, devolve `409` sem alterar nada.
- **Idempotência e consistência**: restrição de unicidade no SKU; transações de banco de dados garantem que stock e pedido são atualizados juntos ou nada é atualizado.
- **Operação e entrega**: health check, migrations, `docker compose up --build`, CI com Ruff, Pyright, pytest contra PostgreSQL real, README e `.env.example`.
- `DEMO_MODE=true`: corre sem chaves externas.

## Capabilities

### New Capabilities
- `product-catalog`: cadastro, consulta, listagem e atualização de produtos com SKU único.
- `atomic-purchase`: compra atômica com bloqueio de linha, verificação de stock, decremento e criação de pedido numa única transação.
- `service-operations`: health checks, migrations, Docker, CI, documentação.

### Modified Capabilities
<!-- Nenhuma: projecto novo, sem specs existentes. -->

## Impact

- **Código novo**: `backend/app/products/`, `backend/app/orders/`, `backend/app/db/`, `backend/migrations/`, `backend/tests/`, `.github/workflows/`.
- **Dependências**: FastAPI, Pydantic v2, SQLAlchemy 2, psycopg 3, Alembic, pytest, Ruff, Pyright; PostgreSQL 16 em contentor.
- **Ambiente**: Windows, Python 3.12, Node e Docker disponíveis localmente. Os testes de integração correm contra PostgreSQL real.
- **Fora do âmbito**: pagamentos reais, webhooks, autenticação de usuários, multi-tenant, fila dedicada.
