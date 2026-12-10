# Padrões State, Observer e Strategy na Sprint 6

## Por quê

A Sprint 6 implementou três padrões de projeto ligados a requisitos já
previstos: transições de status e elegibilidade de gestores (RF20),
notificações sobre mudanças em restaurantes (RF21) e filtros de listagem
(RF22 e RF23). Este change registra a entrega e sua rastreabilidade no
OpenSpec.

## O que muda

- Usa State para controlar transições de status de restaurantes e impedir
  novos vínculos de gestores com restaurantes inativos.
- Usa Observer para notificar gestores vinculados e registrar eventos de
  restaurante no log.
- Usa Strategy para filtrar usuários por perfil ou status e restaurantes por
  status, sem alterar a ordem das listagens.
- Consolida os requisitos RF20–RF23 e as decisões das ADRs 0014–0016.

## Fora de escopo

- Implementar padrões de projeto além de State, Observer e Strategy.
- Persistir notificações entre execuções ou notificar estudantes sobre
  pedidos.
- Adicionar critérios de filtro além dos previstos em RF22 e RF23.
- Implementar aprovação de restaurantes pendentes ou alterar status de
  usuários.
