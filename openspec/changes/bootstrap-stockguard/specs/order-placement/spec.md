# Spec Delta

## Purpose

Criar e cancelar encomendas de forma atómica: o stock e a encomenda mudam juntos ou não mudam de todo, e um reenvio nunca cria uma segunda compra.

## ADDED Requirements

### Requirement: Criação de encomenda
`POST /api/v1/orders` SHALL receber `customer_ref` (1–64 caracteres) e entre 1 e 20 linhas, cada uma com `product_id` e `quantity` (1–10). Linhas repetidas para o mesmo produto MUST ser somadas antes do processamento. O preço de cada linha MUST ser copiado do produto no momento da compra e nunca lido do pedido. Em sucesso, a API MUST devolver `201` com a encomenda em estado `confirmed`, as linhas, os preços e o total.

#### Scenario: Compra simples
- **WHEN** um cliente encomenda 1 unidade de `IPH-15-128`, que tem stock 3
- **THEN** a API devolve `201`, a encomenda fica `confirmed` e o stock passa a 2

#### Scenario: Preço enviado pelo cliente
- **WHEN** o pedido inclui um campo `price_cents` numa linha
- **THEN** a API devolve `422` e nada é criado

### Requirement: Tudo ou nada
A redução de stock de todas as linhas, a encomenda, as linhas e os movimentos MUST ser gravados numa única transacção. Se qualquer linha não tiver stock suficiente ou qualquer passo falhar, MUST NOT ficar nenhuma alteração gravada.

#### Scenario: Uma das linhas sem stock
- **WHEN** uma encomenda tem 2 portáteis (stock 5) e 3 auscultadores (stock 1)
- **THEN** a API devolve `409` com `type` `insufficient-stock` e o detalhe por linha (pedido e disponível), e o stock dos portáteis continua 5

#### Scenario: Falha a meio da transacção
- **WHEN** o stock já foi reduzido e o registo da encomenda falha por um erro injectado no teste
- **THEN** o stock volta ao valor anterior, não existe encomenda nem movimento, e a API devolve `500` sem detalhes internos

### Requirement: Idempotência da criação
`POST /api/v1/orders` MUST exigir o cabeçalho `Idempotency-Key` (8–64 caracteres). Um reenvio com a mesma chave e o mesmo corpo MUST devolver a mesma resposta sem criar outra encomenda nem mexer no stock. A mesma chave com um corpo diferente MUST devolver `422` com `type` `idempotency-key-reused`. As chaves SHALL expirar ao fim de 24 horas.

#### Scenario: Cliente reenvia após timeout de rede
- **WHEN** o cliente não recebe a resposta e reenvia a mesma encomenda com a mesma `Idempotency-Key`
- **THEN** recebe a mesma encomenda e o stock só foi reduzido uma vez

#### Scenario: Reenvio simultâneo com a mesma chave
- **WHEN** dois pedidos com a mesma chave e o mesmo corpo chegam ao mesmo tempo
- **THEN** existe uma única encomenda; um pedido recebe `201` e o outro recebe a mesma resposta ou `409` com `type` `request-in-progress`

### Requirement: Consulta de encomendas
`GET /api/v1/orders/{id}` SHALL devolver a encomenda com linhas, estado e histórico de estados. `GET /api/v1/orders` SHALL listar encomendas com paginação e filtro por `customer_ref` e estado.

#### Scenario: Encomenda inexistente
- **WHEN** alguém pede uma encomenda que não existe
- **THEN** a API devolve `404` com `type` `order-not-found`

### Requirement: Cancelamento com reposição única
`POST /api/v1/orders/{id}/cancel` SHALL passar uma encomenda `confirmed` para `cancelled`, repor o stock de cada linha e criar movimentos `cancellation`, tudo na mesma transacção. Cancelar uma encomenda já cancelada MUST devolver o estado actual sem repor stock outra vez, mesmo com pedidos simultâneos.

#### Scenario: Cancelamento duplo simultâneo
- **WHEN** dois pedidos de cancelamento da mesma encomenda de 2 unidades chegam ao mesmo tempo
- **THEN** o stock sobe exactamente 2 unidades e existe um único conjunto de movimentos `cancellation`
