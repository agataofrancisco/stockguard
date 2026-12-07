# Spec Delta

## Purpose

Permitir que quem avalia o repositório o corra, teste e perceba em poucos minutos, com qualidade verificada automaticamente em cada alteração.

## ADDED Requirements

### Requirement: Ambiente reproduzível
`docker compose up --build` SHALL arrancar a base de dados, aplicar as migrations, carregar o seed e arrancar a API, sem nenhuma configuração manual da base de dados.

#### Scenario: Primeira execução
- **WHEN** alguém clona o repositório, copia `.env.example` para `.env` e corre `docker compose up --build`
- **THEN** a documentação interactiva fica acessível e o produto com stock 1 existe

### Requirement: Health e readiness
`GET /health` SHALL indicar que o processo está vivo. `GET /ready` SHALL verificar a ligação à base de dados e a versão das migrations, e MUST devolver `503` quando não estiver pronto.

#### Scenario: Migrations por aplicar
- **WHEN** a API arranca com a base de dados numa versão anterior
- **THEN** `/ready` devolve `503` com `migrations: "pending"`

### Requirement: Logs estruturados
A API SHALL emitir logs JSON com `request_id`, rota, estado, duração, número de retries de concorrência e estratégia de stock usada. Os logs MUST NOT conter chaves de autenticação.

#### Scenario: Encomenda com retry
- **WHEN** uma encomenda é confirmada à segunda tentativa após um deadlock
- **THEN** o log do pedido tem `concurrency_retries: 1` e `stock_strategy`

### Requirement: Integração contínua
Cada push e pull request SHALL executar formatação e lint, verificação estática de tipos, verificação de divergência entre modelos e migrations, testes unitários, de integração e de concorrência contra a base de dados real. Uma falha em qualquer passo MUST marcar o pipeline como falhado.

#### Scenario: Teste de concorrência a falhar
- **WHEN** uma alteração reintroduz a leitura antes da escrita na estratégia por omissão
- **THEN** o teste "duas compras para um iPhone" falha e o pipeline fica vermelho

### Requirement: Configuração documentada
A configuração SHALL vir de variáveis de ambiente listadas num `.env.example` sem valores reais. Fora do modo demo, chaves em falta ou com valores de exemplo MUST impedir o arranque.

#### Scenario: Chave de exemplo fora do modo demo
- **WHEN** `DEMO_MODE=false` e `ADMIN_API_KEY` tem o valor de exemplo do `.env.example`
- **THEN** a aplicação não arranca e indica a variável

### Requirement: Documentação para quem avalia
O README SHALL explicar o problema com o exemplo das duas compras para um iPhone, a solução, a arquitectura (com diagrama), as tecnologias, como correr, como testar (incluindo só os testes de concorrência), as variáveis de ambiente, os resultados do benchmark medidos e as **limitações conhecidas**. O histórico de commits MUST usar mensagens convencionais e compreensíveis.

#### Scenario: Revisor procura o teste do problema
- **WHEN** um revisor lê o README
- **THEN** encontra o caminho do teste que simula as duas compras simultâneas e o comando para o correr
