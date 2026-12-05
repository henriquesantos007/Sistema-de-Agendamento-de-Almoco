# restaurantes Specification

## Purpose
Gerenciamento dos restaurantes parceiros pelo Administrador: cadastro, consulta, listagem, atualização e remoção (CRUD), preservando o vínculo com os Gestores de Restaurante.

As mensagens entre aspas são exatamente as exibidas pelo sistema. Quando um cadastro ou uma atualização é recusado por mais de um motivo, todas as mensagens são exibidas juntas (ver NF-USA-01).

## Requirements

### Requirement: RF07 — Cadastrar restaurante
O sistema DEVE cadastrar um restaurante quando receber nome, localização, telefone e horário limite de agendamento, com descrição opcional, gerando automaticamente o identificador e a data de cadastro e iniciando o restaurante com status ATIVO. Espaços no início e no fim dos textos são removidos.

**Prioridade:** Essencial
**Casos de uso:** UC12, UC18

#### Scenario: Cadastro válido gera identificador
- **GIVEN** não há restaurantes cadastrados
- **WHEN** o Administrador cadastra o restaurante com nome "Restaurante do CI", localização "Centro de Informática", telefone "83977770000", horário limite 10:30 e sem descrição
- **THEN** o restaurante recebe o id 1, gerado pelo sistema, com status ATIVO e descrição vazia
- **AND** a listagem de restaurantes passa a conter exatamente 1 linha: "[1] Restaurante do CI | Centro de Informática"

#### Scenario: Espaços nas pontas são removidos
- **WHEN** o Administrador cadastra o restaurante com nome "  Restaurante do CI "
- **THEN** o restaurante é cadastrado com o nome "Restaurante do CI"

#### Scenario: Campos obrigatórios ausentes
- **WHEN** o Administrador tenta cadastrar um restaurante com nome, localização e telefone vazios e sem horário limite
- **THEN** o sistema recusa o cadastro informando, de uma só vez, os 4 motivos: "nome e obrigatorio", "localizacao e obrigatorio", "telefone e obrigatorio" e "horario limite de agendamento invalido"
- **AND** a quantidade de restaurantes cadastrados continua 0

### Requirement: RF08 — Consultar restaurante pelo identificador
O sistema DEVE devolver os dados de um restaurante a partir do seu identificador.

**Prioridade:** Importante
**Casos de uso:** UC13

#### Scenario: Restaurante existente
- **GIVEN** o restaurante "Restaurante do CI" está cadastrado com o id 1
- **WHEN** o Administrador consulta o restaurante de id 1
- **THEN** o sistema devolve nome "Restaurante do CI", localização, telefone, horário limite, status e data de cadastro

#### Scenario: Restaurante inexistente
- **GIVEN** não existe restaurante com o id 99
- **WHEN** o Administrador consulta o restaurante de id 99
- **THEN** o sistema informa "restaurante nao encontrado: 99"

### Requirement: RF09 — Listar restaurantes
O sistema DEVE listar todos os restaurantes cadastrados, exibindo para cada um o id, o nome e a localização, na ordem de cadastro.

**Prioridade:** Essencial
**Casos de uso:** UC14

#### Scenario: Listagem com restaurantes
- **GIVEN** foram cadastrados, nesta ordem, "Restaurante do CI" (Centro de Informática) e "Sabor da Terra" (CCEN)
- **WHEN** o Administrador solicita a listagem de restaurantes
- **THEN** o sistema exibe exatamente 2 linhas, nesta ordem: "[1] Restaurante do CI | Centro de Informática" e "[2] Sabor da Terra | CCEN"

#### Scenario: Listagem vazia
- **GIVEN** não há restaurantes cadastrados
- **WHEN** o Administrador solicita a listagem de restaurantes
- **THEN** o sistema exibe 0 restaurantes

### Requirement: RF10 — Atualizar restaurante
O sistema DEVE permitir alterar nome, descrição, localização, telefone e horário limite de um restaurante cadastrado, aplicando as mesmas regras do cadastro e sem alterar o identificador nem a data de cadastro.

**Prioridade:** Essencial
**Casos de uso:** UC15, UC18

#### Scenario: Atualização válida
- **GIVEN** o restaurante de id 1 se chama "Restaurante do CI" e tem horário limite 10:30
- **WHEN** o Administrador atualiza o restaurante 1 para nome "RU do CI" e horário limite 11:00
- **THEN** a consulta do restaurante 1 devolve nome "RU do CI" e horário limite 11:00
- **AND** o id continua 1 e a data de cadastro continua a mesma

#### Scenario: Atualização com dados inválidos
- **GIVEN** o restaurante de id 1 se chama "RU do CI"
- **WHEN** o Administrador tenta atualizar o restaurante 1 com o nome vazio
- **THEN** o sistema recusa a atualização informando "nome e obrigatorio"
- **AND** o restaurante 1 continua com o nome "RU do CI"

#### Scenario: Restaurante inexistente
- **GIVEN** não existe restaurante com o id 99
- **WHEN** o Administrador tenta atualizar o restaurante 99
- **THEN** o sistema informa "restaurante nao encontrado: 99"

### Requirement: RF11 — Remover restaurante
O sistema DEVE remover um restaurante cadastrado, e NÃO DEVE remover um restaurante enquanto houver Gestor de Restaurante vinculado a ele.

**Prioridade:** Essencial
**Casos de uso:** UC16

#### Scenario: Remoção sem gestores vinculados
- **GIVEN** os restaurantes 1 e 2 estão cadastrados e nenhum gestor está vinculado ao restaurante 2
- **WHEN** o Administrador remove o restaurante 2
- **THEN** o sistema informa "Restaurante 2 removido."
- **AND** a listagem de restaurantes passa a conter apenas o restaurante 1

#### Scenario: Restaurante com gestor vinculado
- **GIVEN** o Gestor de Restaurante "carlossouza" está vinculado ao restaurante 1
- **WHEN** o Administrador tenta remover o restaurante 1
- **THEN** o sistema recusa a remoção informando "Remoção recusada: restaurante 1 possui gestores vinculados"
- **AND** o restaurante 1 continua na listagem

#### Scenario: Restaurante inexistente
- **GIVEN** não existe restaurante com o id 99
- **WHEN** o Administrador tenta remover o restaurante 99
- **THEN** o sistema informa "Remoção recusada: restaurante 99 não encontrado."

### Requirement: RF19 — Desfazer a última atualização de restaurante
O sistema DEVE permitir ao Administrador desfazer a atualização de restaurante concluída com sucesso mais recentemente durante a execução atual, restaurando e persistindo o estado do restaurante imediatamente anterior a ela. O sistema DEVE manter disponível somente uma atualização de restaurante para desfazer, independente da atualização de usuário (RF18).

**Prioridade:** Essencial
**Casos de uso:** UC24

#### Scenario: Desfazer a atualização mais recente
- **GIVEN** o restaurante de id 1 se chamava "Restaurante do CI", com horário limite 10:30, e a atualização mais recente o alterou para "RU do CI", com horário limite 11:00
- **WHEN** o Administrador solicita o desfazimento da última atualização de restaurante
- **THEN** o sistema restaura e persiste o nome "Restaurante do CI" e o horário limite 10:30
- **AND** o id continua 1 e a data de cadastro continua a mesma
- **AND** não mantém uma atualização de restaurante disponível para desfazer

#### Scenario: Desfazer quando não há atualização disponível
- **GIVEN** não há atualização de restaurante concluída na execução atual
- **WHEN** o Administrador solicita o desfazimento
- **THEN** o sistema não altera nenhum restaurante
- **AND** informa "Aviso: Não há atualização de restaurante disponível para desfazer."

#### Scenario: Desfazer somente a atualização mais recente
- **GIVEN** o restaurante de id 1 foi atualizado com sucesso para "Primeira" e depois para "Segunda"
- **WHEN** o Administrador solicita o desfazimento duas vezes
- **THEN** a primeira solicitação restaura o nome "Primeira"
- **AND** a segunda solicitação não altera o restaurante

#### Scenario: Atualização inválida não descarta o histórico válido
- **GIVEN** o restaurante de id 1 teve uma atualização concluída com sucesso e uma atualização posterior foi recusada com "nome e obrigatorio"
- **WHEN** o Administrador solicita o desfazimento
- **THEN** o sistema restaura o estado anterior à última atualização válida

#### Scenario: Remoção descarta o desfazimento do mesmo restaurante
- **GIVEN** o restaurante de id 1 teve uma atualização concluída com sucesso
- **WHEN** o Administrador remove o restaurante 1
- **THEN** uma solicitação de desfazimento não altera nenhum restaurante

#### Scenario: Desfazimento independente do de usuários
- **GIVEN** o usuário de id 1 e o restaurante de id 1 foram atualizados, nesta ordem
- **WHEN** o Administrador desfaz a última atualização de restaurante
- **THEN** o usuário de id 1 continua com os dados atualizados
- **AND** o desfazimento da atualização de usuário continua disponível

#### Scenario: Falha ao persistir o desfazimento
- **GIVEN** o armazenamento em arquivo está ativo e há uma atualização de restaurante disponível para desfazer
- **AND** a gravação do arquivo falha durante o desfazimento
- **WHEN** o Administrador solicita o desfazimento
- **THEN** o sistema informa a falha de persistência e o arquivo mantém o estado atualizado
- **AND** a atualização continua disponível para uma nova tentativa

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
