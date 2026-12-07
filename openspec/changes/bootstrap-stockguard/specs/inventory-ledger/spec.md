# Spec Delta

## Purpose

Manter o stock correcto e explicável: cada unidade que entra ou sai tem um movimento registado, e o stock nunca fica negativo.

## ADDED Requirements

### Requirement: Stock nunca negativo
O stock de um produto MUST ser um inteiro maior ou igual a zero em qualquer momento, garantido pela própria base de dados e não apenas pelo código da aplicação.

#### Scenario: Escrita directa que deixaria stock negativo
- **WHEN** uma operação tenta gravar `stock = -1` num produto, mesmo contornando a camada de serviço
- **THEN** a base de dados rejeita a operação e o stock mantém o valor anterior

### Requirement: Livro de movimentos imutável
Cada alteração de stock SHALL criar um movimento com `product_id`, `delta` (inteiro diferente de zero), `reason` (`restock`, `sale`, `cancellation`, `adjustment`), referência opcional à encomenda, autor e data. Os movimentos MUST NOT ser alterados nem apagados pela API.

#### Scenario: Histórico de um produto
- **WHEN** um administrador consulta `GET /api/v1/products/{id}/movements`
- **THEN** recebe todos os movimentos do produto por ordem cronológica, paginados

### Requirement: Invariante stock = soma dos movimentos
Para todo o produto, o stock actual MUST ser igual à soma dos `delta` dos seus movimentos. O stock e o movimento correspondente MUST ser gravados na mesma transacção. Um endpoint de administração SHALL verificar o invariante para todos os produtos e listar divergências.

#### Scenario: Verificação após carga concorrente
- **WHEN** termina um teste com 200 operações concorrentes de venda, cancelamento e entrada
- **THEN** a verificação do invariante não encontra nenhuma divergência

### Requirement: Entrada de stock
`POST /api/v1/products/{id}/restock` SHALL aumentar o stock com `quantity` entre 1 e 100 000 e criar o movimento `restock`. MUST exigir autenticação de administração e MUST aceitar uma chave de idempotência para que um reenvio não duplique a entrada.

#### Scenario: Reenvio da mesma entrada
- **WHEN** a mesma entrada de 10 unidades é enviada duas vezes com o mesmo `Idempotency-Key`
- **THEN** o stock sobe 10 unidades uma única vez e as duas respostas são iguais

### Requirement: Ajuste de inventário
`POST /api/v1/products/{id}/adjustments` SHALL aplicar um `delta` positivo ou negativo com um motivo obrigatório (por exemplo, contagem física ou produto danificado). Um ajuste que deixaria o stock negativo MUST ser rejeitado com `409` e `type` `insufficient-stock`.

#### Scenario: Ajuste maior do que o stock
- **WHEN** o stock é 2 e chega um ajuste com `delta: -3`
- **THEN** a API devolve `409`, o stock continua 2 e não é criado nenhum movimento
