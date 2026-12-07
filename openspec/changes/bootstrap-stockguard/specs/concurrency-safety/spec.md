# Spec Delta

## Purpose

Garantir e demonstrar que o sistema nunca vende mais unidades do que tem, mesmo com muitos pedidos simultâneos, e tornar o problema e a solução visíveis em testes e números medidos.

## ADDED Requirements

### Requirement: Nunca vender a mais
Para qualquer número de pedidos simultâneos, o total de unidades vendidas de um produto MUST NOT exceder o stock disponível no início mais as entradas entretanto registadas. A decisão de haver stock MUST ser tomada de forma atómica na base de dados e não numa leitura anterior à escrita.

#### Scenario: Duas compras para um iPhone
- **WHEN** o produto `IPH-15-128` tem stock 1 e dois clientes o encomendam ao mesmo tempo
- **THEN** exactamente um recebe `201`, o outro recebe `409` `insufficient-stock`, e o stock final é 0

#### Scenario: Cinquenta compras para dez unidades
- **WHEN** 50 pedidos simultâneos de 1 unidade chegam para um produto com stock 10
- **THEN** exactamente 10 encomendas ficam `confirmed`, 40 pedidos recebem `409` e o stock final é 0

### Requirement: Encomendas com vários produtos sem deadlock permanente
Encomendas simultâneas que tocam nos mesmos produtos em ordens diferentes MUST terminar todas com sucesso ou com um erro de negócio claro. O sistema MUST adquirir os bloqueios por ordem determinística de produto e SHALL repetir automaticamente, até 3 vezes com espera curta aleatória, as transacções abortadas por deadlock ou falha de serialização.

#### Scenario: Ordens cruzadas
- **WHEN** 20 encomendas com as linhas `[A, B]` e 20 com `[B, A]` chegam ao mesmo tempo, com stock suficiente para todas
- **THEN** as 40 encomendas ficam `confirmed` e os stocks de A e B descem exactamente 40 unidades cada

#### Scenario: Retries esgotados
- **WHEN** uma transacção é abortada por conflito em 3 tentativas seguidas
- **THEN** a API devolve `503` com `type` `concurrency-conflict` e o cabeçalho `Retry-After`, e nenhuma alteração parcial fica gravada

### Requirement: Estratégias comparáveis
O sistema SHALL implementar as estratégias de redução de stock `atomic_update` (por omissão), `select_for_update` e `optimistic_version`, seleccionáveis por configuração, todas a cumprir os requisitos de não vender a mais. Uma estratégia `naive` (ler, verificar e depois escrever) SHALL existir apenas para testes e demonstração e MUST NOT poder ser activada quando `DEMO_MODE=false`.

#### Scenario: Estratégia ingénua em produção
- **WHEN** a configuração pede a estratégia `naive` com `DEMO_MODE=false`
- **THEN** a aplicação não arranca e indica que a estratégia só existe para demonstração

#### Scenario: Teste que reproduz o problema
- **WHEN** o teste de demonstração corre 2 compras simultâneas com a estratégia `naive` e stock 1, forçando a intercalação das leituras
- **THEN** o teste confirma que as duas compras foram aceites e que o sistema vendeu uma unidade a mais

### Requirement: Testes de concorrência reproduzíveis
Os testes de concorrência MUST correr contra o mesmo motor de base de dados de produção, com ligações independentes por pedido, e MUST verificar no fim o invariante `stock = soma dos movimentos`. SHALL existir um marcador que permita correr só estes testes.

#### Scenario: Corrida dos testes de concorrência no CI
- **WHEN** o CI corre os testes com o marcador de concorrência
- **THEN** todos os cenários deste spec passam contra a base de dados real e o invariante é verificado em cada um

### Requirement: Benchmark medido
Um script SHALL medir, para cada estratégia, débito (encomendas/s), latência p50/p95, número de retries e número de `409` sob um cenário fixo de contenção, e gravar os resultados com data, commit e máquina. O README MUST usar apenas números produzidos por este script ou `TODO: medir`.

#### Scenario: Relatório de benchmark
- **WHEN** o script corre com o cenário "10 produtos quentes, 32 clientes, 2000 encomendas"
- **THEN** produz uma tabela com as três estratégias e as métricas indicadas, e confirma o invariante no fim de cada execução
