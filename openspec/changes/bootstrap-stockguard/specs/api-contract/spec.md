# Spec Delta

## Purpose

Oferecer uma API previsível e documentada: dados validados à entrada, erros num formato único, paginação estável e operações de administração protegidas.

## ADDED Requirements

### Requirement: Documentação interactiva
A API SHALL publicar a especificação OpenAPI e uma página interactiva, com descrição, exemplos de pedido e resposta e respostas de erro possíveis para cada endpoint, sob o prefixo versionado `/api/v1`.

#### Scenario: Documentação de criação de encomenda
- **WHEN** alguém abre a documentação de `POST /api/v1/orders`
- **THEN** vê o cabeçalho `Idempotency-Key` obrigatório, um exemplo de pedido e as respostas `201`, `409`, `422` e `503`

### Requirement: Formato único de erro
Todas as respostas de erro MUST usar `application/problem+json` com `type`, `title`, `status`, `detail` e, quando aplicável, `errors` por campo. Erros internos MUST NOT expor stack traces, SQL nem nomes de tabelas.

#### Scenario: Erro de validação
- **WHEN** um pedido tem `quantity: 0` numa linha
- **THEN** a resposta é `422` em `application/problem+json` com `errors` a apontar para `lines[0].quantity`

#### Scenario: Erro inesperado
- **WHEN** ocorre uma excepção não prevista
- **THEN** a resposta é `500` com `type` `internal-error` e um `request_id`, sem detalhes internos

### Requirement: Validação na fronteira
Todos os pedidos MUST ser validados antes de qualquer acesso à base de dados: tipos, limites, campos desconhecidos rejeitados e tamanho máximo do corpo de 64 KB.

#### Scenario: Campo desconhecido
- **WHEN** um pedido de criação de produto inclui o campo `stock`
- **THEN** a API devolve `422` sem tocar na base de dados

### Requirement: Paginação por cursor
As listagens SHALL usar paginação por cursor opaco com `limit` entre 1 e 100 (por omissão 20) e devolver `next_cursor` quando há mais resultados. A ordem MUST ser estável mesmo com inserções durante a navegação.

#### Scenario: Navegar duas páginas
- **WHEN** existem 30 produtos e o cliente pede `limit=20` e depois usa `next_cursor`
- **THEN** recebe 20 e depois 10 produtos, sem repetições nem omissões

### Requirement: Autenticação por chaves
Operações de administração (produtos, entradas, ajustes, movimentos, verificação de invariantes) MUST exigir uma chave de administração. A criação, consulta e cancelamento de encomendas MUST exigir uma chave de loja. As chaves SHALL ser comparadas em tempo constante e MUST NOT aparecer em logs nem em respostas.

#### Scenario: Chave de loja numa operação de administração
- **WHEN** a chave de loja é usada em `POST /api/v1/products/{id}/restock`
- **THEN** a API devolve `403`

#### Scenario: Pedido sem chave
- **WHEN** um pedido de criação de encomenda não traz chave
- **THEN** a API devolve `401`
