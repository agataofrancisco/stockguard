# PROMPT 12 — StockGuard: gestão de stock que não vende o que não tem

> Origem: vídeo "3 Projetos Que Eu Gostaria de Ver no GitHub de um Júnior" (projecto 2). Este briefing reescreve os critérios do vídeo como especificação executável.

## Missão e produto
Uma loja de electrónica fictícia tem um único iPhone em stock. Duas pessoas tentam comprá-lo praticamente ao mesmo tempo. Os dois pedidos lêem a base de dados, vêem uma unidade disponível e confirmam a compra: a loja vendeu dois telemóveis e só tem um. Não houve erro de sintaxe, a API e a base de dados funcionaram, e mesmo assim o software falhou. Implementa um sistema de gestão de stock e encomendas que resolve este problema de concorrência e que garante, com transacções, que o stock e a encomenda mudam juntos ou não mudam de todo.

## Arquitectura técnica obrigatória
- Backend Python/FastAPI, PostgreSQL, migrations versionadas.
- A base de dados só deixa reduzir o stock quando ainda existe quantidade disponível (decremento condicional atómico e restrição `CHECK`), e das duas compras simultâneas apenas uma retira o produto.
- Reduzir o stock e registar a encomenda acontecem na mesma transacção: se o registo da encomenda falhar, o stock volta atrás.
- Validação dos dados que entram, documentação OpenAPI, erros consistentes.
- Testes unitários e de integração, incluindo um **teste automatizado que simula duas compras simultâneas de um produto com uma unidade**.
- Ruff, Pyright e pytest; Docker Compose que arranca o ambiente sem configurar a base de dados à mão; CI no GitHub Actions que corre os testes em cada push.

## Avaliação e aceitação
Testes de concorrência contra PostgreSQL real: 2 compras para 1 unidade, 50 compras para 10 unidades, encomendas com vários produtos em ordens diferentes (sem deadlocks), falha injectada a meio da transacção (rollback), reenvio da mesma encomenda (idempotência) e cancelamento duplo. Uma estratégia "ingénua" (ler e depois escrever) existe apenas como demonstração e o teste mostra-a a vender a mais. O invariante `stock = soma dos movimentos` é verificado no fim de cada teste.

## Diferencial para o portefólio
Um sistema pequeno, bem organizado e consistente, não 50 microsserviços. O README explica o problema com o exemplo do iPhone, mostra o teste que o reproduz e o que o resolve, compara as estratégias (decremento condicional, `SELECT ... FOR UPDATE`, versão optimista) com números medidos e lista as limitações conhecidas.

## Regras de execução (obrigatórias)
Normas comuns do portefólio: Python 3.12, tipagem verificada com Pyright, Pydantic v2, `.env.example`, FastAPI com OpenAPI, Ruff, pytest, Alembic, logging estruturado, Dockerfile e `docker-compose.yml`, CI no GitHub Actions, README que permita correr o projecto em poucos minutos, `docs/case-study.md` e `docs/learn/` com métricas REAIS ou `TODO: medir`. Commits convencionais e compreensíveis.
