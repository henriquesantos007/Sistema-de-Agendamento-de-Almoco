# ADR-0013: Estender Command e Memento para desfazer a atualização de restaurante

- Status: Aceito; parcialmente substituído pelo [ADR-0018](./0018-command-em-toda-a-fachada.md)
- Data: 2026-12-05

## Contexto

O enunciado da Sprint 5 pede o padrão Memento para desfazer "apenas a última
atualização dessa nova entidade". A nova entidade do projeto, criada na
Sprint 3, é o `Restaurante`. O [ADR-0012](./0012-command-e-memento-para-desfazer.md)
aplicou Command e Memento à atualização de `Usuario`, mas a atualização de
restaurante continuava delegada diretamente ao controlador, sem desfazimento.

A lógica do Memento do ADR-0012 (cópia profunda do estado, associada à classe e
ao identificador de origem) servia igualmente para o restaurante, e duplicá-la
violaria o CONTRIBUTING.

## Decisão

- Extrair `MementoEntidade` e `OriginadorMemento` para `source/dominio/memento.py`.
  `UsuarioMemento` e o novo `RestauranteMemento` passam a herdar de
  `MementoEntidade`; `Usuario` e `Restaurante` herdam de `OriginadorMemento` e
  só informam a classe do seu memento.
- Criar `ComandoAtualizarRestaurante` em `source/aplicacao/comandos/`. Ele
  captura o memento antes de delegar a atualização ao `ControladorRestaurante`
  (*Receiver*) e, ao desfazer, restaura o restaurante e pede ao controlador que
  o persista (`regravar`). O comando recebe só três parâmetros (controlador,
  id e dados), como pede o CONTRIBUTING.
- A `FacadeSingletonController` (*Invoker*) passa a usar o comando em
  `atualizar_restaurante` e guarda somente a última atualização de restaurante
  bem-sucedida em `_ultima_atualizacao_restaurante`, separada da de usuário.
  `desfazer_ultima_atualizacao_restaurante` consome o comando; a remoção do
  mesmo restaurante o descarta.

## Consequências

- O requisito da Sprint 5 fica atendido para a nova entidade, e o desfazimento
  de usuário (RF18) continua igual.
- Os dois históricos são independentes: desfazer um restaurante não consome a
  atualização de usuário disponível, e vice-versa.
- Se a gravação do desfazimento falhar, o comando é mantido para nova tentativa,
  como no ADR-0012.
- O histórico vale apenas para a execução atual e não é persistido.

## Alternativas consideradas

- Um único histórico para as duas entidades: rejeitada porque o enunciado pede
  desfazer a última atualização *da entidade*, e um histórico comum faria uma
  atualização de usuário apagar a possibilidade de desfazer a de restaurante.
- Copiar `UsuarioMemento` para o restaurante: rejeitada por duplicar código.
