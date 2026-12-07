# Spec Delta — Product Catalog

## Purpose

Gerenciar o catálogo de produtos: cadastro, consulta, listagem e atualização com SKU único.

## ADDED Requirements

### Requirement: SKU único
O campo `sku` SHALL ser único. Tentativa de criar um produto com SKU existente SHALL devolver `409`.

### Requirement: CRUD de produtos
SHALL existir endpoints para listar produtos, criar produto, obter produto por ID e atualizar produto.

### Requirement: Produto inexistente
Consulta ou atualização de produto com ID não existente SHALL devolver `404`.
