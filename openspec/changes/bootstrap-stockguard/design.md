# Design

## Context

O repositório está vazio. Motivação e âmbito: ver `proposal.md`. Requisitos: ver `specs/`.

Restrições do ambiente: Windows, Python 3.12, Node e Docker disponíveis, sem GPU.

Objectivo pedagógico: cada decisão tem de ser explicável numa entrevista. A pergunta central do projecto é "como garantes consistência de dados quando duas operações tentam modificar o mesmo recurso ao mesmo tempo?". Por isso usamos transações atómicas com `SELECT ... FOR UPDATE` em vez de confiar na aplicação para serializar acessos.

## Goals / Non-Goals

**Goals:**
- Fluxo visível: `criar produto → consultar stock → comprar (atómico) → decrementar stock → criar pedido`.
- A base de dados garante consistência: `SELECT ... FOR UPDATE` bloqueia a linha do produto durante a transação.
- Testes de concorrência que simulam duas compras simultâneas do último item.

**Non-Goals:**
- Pagamentos reais, webhooks, Stripe.
- Autenticação de usuários, SSO.
- Multi-tenant, fila dedicada (Redis/RabbitMQ/SQS).

## Decisions

### D1 — Transação atómica com SELECT ... FOR UPDATE

A compra (`purchase` no `app/orders/service.py`) faz:
1. `SELECT * FROM products WHERE id = :id FOR UPDATE` — bloqueia a linha.
2. Verifica `stock >= quantity`.
3. Decrementa `stock -= quantity`.
4. Cria a `Order` com `status = completed`.
5. Commit.

**Porquê:** o banco de dados garante que apenas uma transação por vez modifica o stock. Duas compras simultâneas do último item resultam em uma sucesso e outra com `409 insufficient_stock`.

**Alternativa rejeitada:** verificar stock na aplicação sem bloqueio (race condition — overselling).

### D2 — Persistência: PostgreSQL + SQLAlchemy 2 + Alembic

Tabelas: `products` (sku único, stock), `orders` (product_id, quantity, preços, status).

**Porquê PostgreSQL:** precisamos de `FOR UPDATE` e transações ACID reais.

### D3 — SKU único como chave de negócio

`sku` tem restrição `UNIQUE`. Evita produtos duplicados no catálogo.

### D4 — Qualidade e CI

Ruff (lint + format), Pyright em modo `strict`, pytest com marcadores `unit`/`integration`. GitHub Actions com serviço `postgres:16`, jobs: `lint`, `typecheck`, `test`.

### D5 — Documentação

`README.md` com problema, diagrama, stack, como correr, como testar, variáveis, limitações conhecidas.

## Risks / Trade-offs

- [Overselling sem bloqueio] → mitigado com `SELECT ... FOR UPDATE`.
- [Testes de concorrência são complexos] → testamos com múltiplas requisições simultâneas no cliente de teste.
- [Sem fila dedicada] — suficiente para o portefólio; documentado como limitação.

## Migration Plan

Não há migração (projecto novo).

## Open Questions

- Nenhuma por agora.
