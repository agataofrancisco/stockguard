# StockGuard: o último item não pode ser vendido duas vezes

## Problema e regra de negócio

Uma loja com uma unidade em stock recebe duas compras quase ao mesmo tempo. O resultado aceitável é uma encomenda confirmada, uma resposta de stock insuficiente e stock final igual a zero. O decremento e a criação da encomenda ocorrem na mesma transação PostgreSQL, após `SELECT ... FOR UPDATE` na linha do produto.

## Evidência local em 2026-12-07

- O teste `test_duas_compras_simultaneas_do_ultimo_item` inicia duas requisições em threads independentes, sincronizadas por barreira, contra PostgreSQL 16 real. Os códigos obtidos foram `201` e `409`; a leitura posterior mostrou stock zero.
- A suite completa passou: 8 testes. Ruff `check` e `format --check` passaram; Pyright passou com modo `basic` e as dependências instaladas.
- O teste sequencial antigo, que comprava primeiro e só depois tentava novamente, foi mantido como cenário distinto. Ele, por si só, não demonstrava segurança sob concorrência.

## Limitações

- A avaliação usa dados sintéticos e duas chamadas concorrentes. Falta medir carga maior, vários produtos por pedido, rollback com falha injetada e idempotência de reenvios.
- O projeto não inclui pagamentos, autenticação nem métricas comerciais observadas.
- O workflow foi corrigido para a branch `main`, mas o resultado remoto depende da execução de GitHub Actions; a execução local acima é a evidência disponível.
