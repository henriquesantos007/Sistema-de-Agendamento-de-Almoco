# notificacoes Specification

## Purpose
Avisar os Gestores de Restaurante sobre mudanças feitas no restaurante ao qual estão vinculados, atendendo ao item "notificações" do documento de visão.

As mensagens entre aspas são exatamente as registradas pelo sistema.

## Requirements

### Requirement: RF21 — Notificar gestores sobre mudanças no restaurante
O sistema DEVE gerar uma notificação para cada Gestor de Restaurante vinculado a um restaurante sempre que esse restaurante for atualizado, ativado, desativado ou tiver a última atualização desfeita, e DEVE permitir consultar as notificações de um usuário durante a execução atual. O sistema DEVE registrar no log cada mudança persistida, inclusive remoções bem-sucedidas, sem dados pessoais. Conforme RF11, uma remoção bem-sucedida não tem gestores vinculados e, portanto, não gera notificações para gestores. Operações recusadas NÃO DEVEM gerar notificações nem eventos no log.

**Prioridade:** Importante
**Casos de uso:** UC26, UC15, UC16, UC24, UC25

#### Scenario: Gestor notificado sobre atualização e desativação
- **GIVEN** o gestor "carlos" está vinculado ao restaurante 1, "Restaurante do CI"
- **WHEN** o Administrador atualiza o nome do restaurante 1 para "RU do CI" e depois o desativa
- **THEN** as notificações do gestor "carlos" são, nesta ordem, "Os dados do restaurante 'RU do CI' foram atualizados." e "O restaurante 'RU do CI' foi desativado."

#### Scenario: Notificação do desfazimento
- **GIVEN** o gestor "carlos" está vinculado ao restaurante 1, cuja última atualização o renomeou de "Restaurante do CI" para "RU do CI"
- **WHEN** o Administrador desfaz a última atualização de restaurante
- **THEN** o gestor recebe "A última atualização do restaurante 'Restaurante do CI' foi desfeita."

#### Scenario: Somente gestores do restaurante alterado
- **GIVEN** o gestor "carlos" está vinculado ao restaurante 1 e a gestora "dora" ao restaurante 2
- **WHEN** o Administrador desativa o restaurante 1
- **THEN** "carlos" recebe 1 notificação e "dora" recebe 0 notificações

#### Scenario: Operação recusada não notifica
- **GIVEN** o gestor "carlos" está vinculado ao restaurante 1
- **WHEN** o Administrador tenta remover o restaurante 1 e a remoção é recusada por haver gestor vinculado
- **THEN** o gestor "carlos" continua com 0 notificações
- **AND** o log não registra o evento "restaurante_removido"

#### Scenario: Remoção bem-sucedida é registrada sem notificar gestores
- **GIVEN** o restaurante de id 1 não tem gestores vinculados
- **WHEN** o Administrador remove o restaurante 1 com sucesso
- **THEN** o log registra o evento "restaurante_removido" com o detalhe "restaurante_id=1"
- **AND** o evento não inclui o nome do restaurante nem dados de usuários
- **AND** nenhum gestor recebe notificação pela remoção

#### Scenario: Registro no log sem dados pessoais
- **WHEN** o restaurante de id 3 é ativado
- **THEN** o log registra o evento "restaurante_ativado" com o detalhe "restaurante_id=3", sem o nome do restaurante nem dados de usuários

#### Scenario: Usuário sem notificações
- **WHEN** o Administrador consulta as notificações de um usuário que não recebeu nenhuma
- **THEN** o sistema exibe 0 notificações
