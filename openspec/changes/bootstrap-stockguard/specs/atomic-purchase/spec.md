# Spec Delta — Atomic Purchase

## Purpose

Garantir que a compra de um produto seja atómica: verificar stock, reservar e criar o pedido numa única transação de base de dados, evitando overselling quando duas compras chegam ao mesmo tempo.

## ADDED Requirements

### Requirement: Compra atómica com bloqueio de linha
`POST /orders` SHALL bloquear a linha do produto com `SELECT ... FOR UPDATE` dentro de uma transação, verificar se `stock >= quantity`, decrementar o stock e criar o pedido. Se não houver stock suficiente, SHALL devolver `409` sem alterar nada.

#### Scenario: Último item, duas compras simultâneas
- **WHEN** um produto tem `stock: 1` e duas requisições de compra chegam ao mesmo tempo
- **THEN** exatamente uma recebe `201` com o pedido criado e o stock decrementado para 0; a outra recebe `409` com `error: "insufficient_stock"`

### Requirement: Stock insuficiente
Quando `stock < quantity`, a compra SHALL falhar com `409` e o stock SHALL permanecer inalterado.

#### Scenario: Tentativa de comprar mais do que o disponível
- **WHEN** um produto tem `stock: 1` e chega uma compra de `quantity: 5`
- **THEN** a API devolve `409` e o stock continua em 1

### Requirement: Transação atómica
Stock e pedido SHALL ser atualizados na mesma transação. Se alguma operação falhar, todas as alterações SHALL ser desfeitas (rollback).
