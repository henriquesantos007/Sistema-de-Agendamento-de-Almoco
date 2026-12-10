## ADDED Requirements

### Requirement: RF20 — Ativar e desativar restaurante
O sistema DEVE permitir ao Administrador desativar um restaurante ativo e ativar um restaurante inativo ou pendente. O sistema NÃO DEVE vincular um novo Gestor de Restaurante a um restaurante que não esteja ativo; um gestor já vinculado mantém o vínculo e pode ter seus dados atualizados.

**Prioridade:** Importante
**Casos de uso:** UC25, UC11

#### Scenario: Desativar restaurante ativo
- **GIVEN** o restaurante de id 1 está com status ATIVO
- **WHEN** o Administrador desativa o restaurante 1
- **THEN** a consulta do restaurante 1 informa o status INATIVO
- **AND** o status INATIVO é mantido após reiniciar o sistema com armazenamento em arquivo

#### Scenario: Ativar restaurante inativo
- **GIVEN** o restaurante de id 1 está com status INATIVO
- **WHEN** o Administrador ativa o restaurante 1
- **THEN** a consulta do restaurante 1 informa o status ATIVO

#### Scenario: Ativar restaurante pendente
- **GIVEN** o restaurante de id 1 está com status PENDENTE
- **WHEN** o Administrador ativa o restaurante 1
- **THEN** a consulta do restaurante 1 informa o status ATIVO

#### Scenario: Transição inválida
- **GIVEN** o restaurante de id 1 está com status ATIVO
- **WHEN** o Administrador tenta ativar o restaurante 1
- **THEN** o sistema recusa a operação informando "restaurante ja esta ativo"
- **AND** ao tentar desativar um restaurante já INATIVO, o sistema informa "restaurante ja esta inativo"

#### Scenario: Restaurante inativo não aceita novo gestor
- **GIVEN** o restaurante de id 1 está com status INATIVO
- **WHEN** o Administrador cadastra um Gestor de Restaurante vinculado ao restaurante 1
- **THEN** o sistema recusa o cadastro informando "restaurante inativo nao aceita gestor"

#### Scenario: Gestor já vinculado continua editável
- **GIVEN** o gestor "carlossouza" está vinculado ao restaurante 1, que foi desativado depois
- **WHEN** o Administrador atualiza o telefone do gestor
- **THEN** a atualização é aceita e o vínculo com o restaurante 1 é mantido

#### Scenario: Desfazer atualização não reverte o status
- **GIVEN** o restaurante de id 1 foi atualizado e, em seguida, desativado
- **WHEN** o Administrador desfaz a última atualização de restaurante (RF19)
- **THEN** os dados cadastrais anteriores são restaurados
- **AND** o restaurante continua com status INATIVO

#### Scenario: Restaurante inexistente
- **WHEN** o Administrador tenta desativar o restaurante 99, que não existe
- **THEN** o sistema informa "restaurante nao encontrado: 99"

### Requirement: RF23 — Filtrar restaurantes por status
O sistema DEVE permitir listar somente os restaurantes de um status (ATIVO, INATIVO ou PENDENTE), mantendo a ordem de cadastro. Sem filtro, a listagem continua trazendo todos os restaurantes (RF09).

**Prioridade:** Desejável
**Casos de uso:** UC27, UC14

#### Scenario: Listar somente os ativos
- **GIVEN** os restaurantes 1, 2 e 3 estão cadastrados e o restaurante 2 foi desativado
- **WHEN** o Administrador lista os restaurantes com status ATIVO
- **THEN** o sistema exibe exatamente os restaurantes 1 e 3, nesta ordem

#### Scenario: Listar somente os inativos
- **GIVEN** o restaurante 2, "Sabor da Terra", é o único com status INATIVO
- **WHEN** o Administrador lista os restaurantes com status INATIVO
- **THEN** o sistema exibe exatamente "Sabor da Terra"

#### Scenario: Listar somente os pendentes
- **GIVEN** o restaurante 3 está com status PENDENTE e os demais restaurantes têm outros status
- **WHEN** o Administrador lista os restaurantes com status PENDENTE
- **THEN** o sistema exibe exatamente o restaurante 3
