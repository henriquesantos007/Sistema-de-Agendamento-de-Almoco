# Design: Padrões State, Observer e Strategy na Sprint 6

## Contexto

A entrega reúne comportamentos relacionados ao ciclo de vida dos restaurantes:
o State controla os status, o Observer comunica mudanças decorrentes dessas
operações e o Strategy permite filtrar as listagens pelos status. O filtro de
usuários por perfil ou status também conclui o UC07, previsto desde a Sprint 1.

## Decisões

- **State:** `Restaurante` delega `ativar`, `desativar` e `aceita_gestor` a
  `EstadoAtivo`, `EstadoInativo` ou `EstadoPendente`. Transições inválidas são
  recusadas; a regra de elegibilidade se aplica a novos vínculos, sem impedir
  a edição de gestores já vinculados. A leitura de arquivos preserva
  compatibilidade com o formato anterior.
- **Observer:** `ControladorRestaurante` publica eventos após alterações
  persistidas. `NotificadorGestores` avisa os gestores vinculados e
  `ObservadorLogRestaurante` registra o tipo e o id do restaurante. Operações
  recusadas não publicam eventos; os observadores são síncronos e as
  notificações duram somente durante a execução atual.
- **Strategy:** `EstrategiaFiltro` define `aceita(item)`. Estratégias
  concretas filtram usuários por perfil ou status e restaurantes por status.
  Os controladores mantêm a ordem de cadastro, e a ausência de estratégia
  mantém o comportamento anterior.
- A CLI escolhe os filtros e os repassa pela fachada; a fachada inscreve os
  observadores; os controladores aplicam estratégias e publicam eventos.

## Consequências

- Cada comportamento fica encapsulado no padrão correspondente, sem espalhar
  transições, notificações ou condicionais de filtro pelos clientes.
- Os requisitos funcionais permanecem especificados nas specs canônicas e
  seus deltas são registrados neste change.
- As decisões arquiteturais estão nas
  [ADRs 0014](../../../../docs/07-arquitetura/adr/0014-state-para-status-do-restaurante.md),
  [0015](../../../../docs/07-arquitetura/adr/0015-observer-para-notificacoes-de-restaurante.md)
  e
  [0016](../../../../docs/07-arquitetura/adr/0016-strategy-para-filtros-de-listagem.md).
