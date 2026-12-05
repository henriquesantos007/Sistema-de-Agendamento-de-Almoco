# Tarefas

- [x] Implementar State para os status de restaurante, transições e validação
  de novos vínculos de gestores (`feat(restaurantes)`).
- [x] Implementar Subject e Observer para notificar gestores vinculados e
  registrar eventos após mudanças persistidas (`feat(eventos)`).
- [x] Implementar Strategy para filtros de usuários e restaurantes e integrar
  as estratégias às listagens (`feat(filtros)`).
- [x] Cobrir transições (incluindo ativação a partir de PENDENTE), persistência,
  notificações, recusas e filtros de todos os status, ordenação e chamadas sem
  filtro (`test`).
- [x] Especificar RF20–RF23, atualizar a rastreabilidade e registrar as
  decisões nas ADRs 0014–0016 (`docs`).
- [x] Esclarecer no RF21 que remoções válidas são registradas no log, sem
  notificação a gestores por causa da restrição do RF11, e cobrir remoções
  válidas e recusadas (`docs`, `test`).
