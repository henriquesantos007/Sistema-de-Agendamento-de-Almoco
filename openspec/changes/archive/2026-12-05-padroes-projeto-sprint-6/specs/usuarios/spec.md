## ADDED Requirements

### Requirement: RF22 — Filtrar usuários por perfil ou status
O sistema DEVE permitir listar somente os usuários de um perfil (Estudante, Gestor de Restaurante ou Administrador) ou de um status (ATIVO, INATIVO ou BLOQUEADO), mantendo a ordem de cadastro. Sem filtro, a listagem continua trazendo todos os usuários (RF04).

**Prioridade:** Desejável
**Casos de uso:** UC07, UC06

#### Scenario: Filtrar por perfil
- **GIVEN** foram cadastrados, nesta ordem, "ana" (Estudante), "carlos" (Gestor de Restaurante), "admin" (Administrador) e "bia" (Estudante)
- **WHEN** o Administrador lista os usuários com o perfil Estudante
- **THEN** o sistema exibe exatamente "ana" e "bia", nesta ordem

#### Scenario: Filtrar por status sem resultados
- **GIVEN** todos os 4 usuários cadastrados estão com status ATIVO
- **WHEN** o Administrador lista os usuários com status BLOQUEADO
- **THEN** o sistema exibe 0 usuários

#### Scenario: Filtro não altera os cadastros
- **WHEN** o Administrador lista os usuários com qualquer filtro
- **THEN** a quantidade de usuários cadastrados informada no resumo de entidades (RF12) não muda
