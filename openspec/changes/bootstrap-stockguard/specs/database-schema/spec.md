# Spec Delta

## Purpose

Manter a estrutura da base de dados versionada, reproduzível e protegida por restrições de integridade, para que as regras críticas não dependam só do código da aplicação.

## ADDED Requirements

### Requirement: Migrations versionadas e reversíveis
Toda a alteração ao schema MUST ser feita por uma migration versionada no repositório. Cada migration SHALL ter passo de aplicação e de reversão, e aplicar todas a partir de uma base de dados vazia MUST produzir o schema completo.

#### Scenario: Base de dados nova
- **WHEN** as migrations são aplicadas a uma base de dados vazia
- **THEN** todas as tabelas, restrições e índices existem e a versão actual fica registada

#### Scenario: Ida e volta
- **WHEN** as migrations são revertidas até ao início e aplicadas de novo
- **THEN** o processo termina sem erros e o schema final é igual ao inicial

### Requirement: Schema coerente com o código
O CI MUST falhar se os modelos da aplicação e as migrations divergirem (uma alteração de modelo sem migration correspondente).

#### Scenario: Coluna nova sem migration
- **WHEN** um commit acrescenta um campo a um modelo sem criar a migration
- **THEN** a verificação de divergência do CI falha e indica a diferença

### Requirement: Restrições de integridade na base de dados
A base de dados MUST impor: stock `>= 0`; `sku` único sem distinção de maiúsculas; `price_cents > 0`; `quantity` das linhas entre 1 e 10; `delta` dos movimentos diferente de zero; chaves estrangeiras entre linhas, encomendas, produtos e movimentos; e unicidade das chaves de idempotência por âmbito.

#### Scenario: Linha de encomenda com quantidade zero inserida directamente
- **WHEN** um teste insere directamente na base de dados uma linha com `quantity = 0`
- **THEN** a base de dados rejeita a inserção

### Requirement: Dinheiro sem vírgula flutuante
Valores monetários MUST ser guardados como inteiros em cêntimos, com moeda única `EUR`, e os totais MUST ser calculados em inteiros.

#### Scenario: Total de uma encomenda
- **WHEN** uma encomenda tem 3 unidades a `1999` cêntimos
- **THEN** o total gravado é `5997` cêntimos, sem arredondamentos

### Requirement: Dados de demonstração
Um comando de seed SHALL carregar produtos de exemplo com stock baixo (incluindo um produto com stock 1) e MUST ser idempotente.

#### Scenario: Seed corrido duas vezes
- **WHEN** o seed corre duas vezes seguidas
- **THEN** não há produtos duplicados e o stock não é somado duas vezes
