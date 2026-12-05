# ADR-0016: Usar Strategy para os filtros de listagem

- Status: Aceito
- Data: 2026-12-05

## Contexto

O diagrama de casos de uso prevê, desde a Sprint 1, o UC07 "Filtrar Usuários
por Perfil/Status", que nunca foi implementado. Com o status do restaurante
passando a mudar (ADR-0014), listar só os restaurantes ativos ou inativos
também se tornou útil. Cada critério novo exigiria um método novo de listagem
nos controladores e na fachada (`listar_estudantes`, `listar_inativos`...) ou
um `if` por critério.

## Decisão

Aplicar o padrão **Strategy** em `source/aplicacao/filtros/`:

- `EstrategiaFiltro` é a interface, com `aceita(item)`. As estratégias
  concretas são `SemFiltro`, `FiltroUsuarioPorPerfil`, `FiltroUsuarioPorStatus`
  e `FiltroRestaurantePorStatus`.
- `ControladorUsuario.listar_todos` e `ControladorRestaurante.listar_todos`
  (*Context*) recebem a estratégia opcional e delegam a seleção a ela pela
  função `filtrar`, que mantém a ordem de cadastro. Sem estratégia, a listagem
  traz todos os itens, como antes.
- A fachada repassa a estratégia em `listar_usuarios` e `listar_restaurantes`;
  quem escolhe a estratégia é o cliente (a CLI).

## Consequências

- Um critério novo é uma nova classe de estratégia, sem mudar controladores nem
  a fachada.
- As chamadas antigas, sem filtro, continuam funcionando sem alteração.
- A filtragem é feita em memória sobre o resultado do repositório, o que basta
  para o volume previsto (NF-DES-02); um banco de dados poderia, no futuro,
  traduzir a estratégia para uma consulta.

## Alternativas consideradas

- Um método de listagem por critério: rejeitada pela multiplicação de métodos
  na fachada e nos controladores.
- Receber uma função (`lambda`) como filtro: rejeitada porque os critérios
  ficariam anônimos e espalhados pela CLI, sem nome nem teste próprio.
