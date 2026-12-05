# usuarios Specification

## Purpose
Gerenciamento dos usuários do sistema (Administrador, Estudante e Gestor de Restaurante): cadastro com validação de login e senha, impedimento de dados duplicados, atualização, listagem, remoção, desfazimento da última atualização e escolha do mecanismo de armazenamento.

As mensagens entre aspas são exatamente as exibidas pelo sistema. Quando um cadastro é recusado por mais de um motivo, todas as mensagens são exibidas juntas (ver NF-USA-01).

## Requirements

### Requirement: RF01 — Cadastrar usuário
O sistema DEVE cadastrar um usuário quando receber perfil, nome, login, e-mail, senha e telefone válidos, além da matrícula (perfil Estudante) ou do restaurante (perfil Gestor de Restaurante), gerando automaticamente o identificador do usuário.

**Prioridade:** Essencial
**Casos de uso:** UC05, UC01, UC11

#### Scenario: Cadastro válido gera identificador
- **GIVEN** não há usuários cadastrados
- **WHEN** o Administrador cadastra um Estudante com nome "Victor", login "victor", e-mail "victor@ci.ufpb.br", senha "Reserva#2026", telefone "83999990000" e matrícula "2026001"
- **THEN** o usuário recebe o id 1, gerado pelo sistema
- **AND** a listagem passa a conter exatamente 1 usuário: "[1] estudante | victor | victor@ci.ufpb.br"

#### Scenario: Campo obrigatório vazio
- **WHEN** o Administrador tenta cadastrar um usuário com o nome vazio
- **THEN** o sistema recusa o cadastro informando "nome e obrigatorio"

#### Scenario: E-mail em formato inválido
- **WHEN** o Administrador informa o e-mail "victor@"
- **THEN** o sistema recusa o cadastro informando "e-mail invalido"

#### Scenario: Perfil inexistente
- **WHEN** o Administrador informa o perfil "visitante"
- **THEN** o sistema recusa o cadastro informando "perfil invalido"

#### Scenario: Estudante sem matrícula
- **WHEN** o Administrador cadastra um Estudante sem informar a matrícula
- **THEN** o sistema recusa o cadastro informando "matricula e obrigatoria para estudante"

#### Scenario: Gestor sem restaurante
- **WHEN** o Administrador cadastra um Gestor de Restaurante sem informar o restaurante
- **THEN** o sistema recusa o cadastro informando "restaurante e obrigatorio para gestor"

#### Scenario: Gestor referencia restaurante inexistente
- **WHEN** o Administrador cadastra um Gestor de Restaurante com um identificador de restaurante que não está cadastrado
- **THEN** o sistema recusa o cadastro informando "restaurante nao encontrado"

### Requirement: RF02 — Regras de login
O sistema DEVE aceitar apenas logins não vazios, com no máximo 12 caracteres e sem números, desconsiderando espaços no início e no fim.

**Prioridade:** Essencial
**Casos de uso:** UC10

#### Scenario: Login vazio
- **WHEN** o Administrador informa o login "" (ou apenas espaços)
- **THEN** o sistema recusa o cadastro informando "login e obrigatorio"

#### Scenario: Login com exatamente 12 caracteres (limite)
- **WHEN** o Administrador informa o login "mariaeduarda" (12 caracteres)
- **THEN** o login é aceito

#### Scenario: Login com 13 caracteres (limite + 1)
- **WHEN** o Administrador informa o login "mariaeduardas" (13 caracteres)
- **THEN** o sistema recusa o cadastro informando "login deve ter no maximo 12 caracteres"

#### Scenario: Login com números
- **WHEN** o Administrador informa o login "victor2026"
- **THEN** o sistema recusa o cadastro informando "login nao pode conter numeros"

#### Scenario: Espaços nas pontas são removidos
- **WHEN** o Administrador informa o login " victor "
- **THEN** o usuário é cadastrado com o login "victor"

### Requirement: RF03 — Regras de senha
O sistema DEVE aceitar apenas senhas que sigam a política padrão do AWS IAM: de 8 a 128 caracteres, com pelo menos 3 dos 4 tipos de caracteres (maiúsculas, minúsculas, números e os especiais `! @ # $ % ^ & * ( ) _ + - = [ ] { } | '`) e diferentes do login e do e-mail.

**Prioridade:** Essencial
**Casos de uso:** UC10

#### Scenario: Senha com 8 caracteres (limite mínimo)
- **WHEN** o Administrador informa a senha "Almoco#1" (8 caracteres)
- **THEN** a senha é aceita

#### Scenario: Senha com 7 caracteres (limite mínimo − 1)
- **WHEN** o Administrador informa a senha "Almo#12" (7 caracteres)
- **THEN** o sistema recusa o cadastro informando "senha deve ter no minimo 8 caracteres"

#### Scenario: Senha com 128 caracteres (limite máximo)
- **WHEN** o Administrador informa uma senha de 128 caracteres: "Aa#1" seguido de 124 letras "a"
- **THEN** a senha é aceita

#### Scenario: Senha com 129 caracteres (limite máximo + 1)
- **WHEN** o Administrador informa uma senha de 129 caracteres: "Aa#1" seguido de 125 letras "a"
- **THEN** o sistema recusa o cadastro informando "senha deve ter no maximo 128 caracteres"

#### Scenario: Senha com exatamente 3 tipos de caracteres
- **WHEN** o Administrador informa a senha "almoco#2026" (minúsculas, especial e números)
- **THEN** a senha é aceita

#### Scenario: Senha com apenas 1 tipo de caractere
- **WHEN** o Administrador informa a senha "senhaforte" (apenas minúsculas)
- **THEN** o sistema recusa o cadastro informando "senha deve conter ao menos 3 dos 4 tipos de caracteres: maiusculas, minusculas, numeros e especiais (! @ # $ % ^ & * ( ) _ + - = [ ] { } | ')"

#### Scenario: Senha igual ao login
- **WHEN** o Administrador informa o login "Almoco#CI" e a senha "Almoco#CI"
- **THEN** o sistema recusa o cadastro informando "senha nao pode ser identica ao login"

#### Scenario: Senha igual ao e-mail
- **WHEN** o Administrador informa o e-mail "ana.Silva@ci.br" e a senha "ana.Silva@ci.br"
- **THEN** o sistema recusa o cadastro informando "senha nao pode ser identica ao e-mail"

### Requirement: RF04 — Listar usuários
O sistema DEVE listar todos os usuários cadastrados, exibindo para cada um o id, o perfil, o login e o e-mail, na ordem de cadastro.

**Prioridade:** Essencial
**Casos de uso:** UC06

#### Scenario: Listagem com usuários
- **GIVEN** foram cadastrados, nesta ordem, os usuários "ana" (Estudante), "bia" (Gestor de Restaurante) e "caio" (Administrador)
- **WHEN** o Administrador solicita a listagem
- **THEN** o sistema exibe exatamente 3 linhas, nesta ordem: "[1] estudante | ana | ...", "[2] gestor_restaurante | bia | ..." e "[3] administrador | caio | ..."

#### Scenario: Listagem vazia
- **GIVEN** não há usuários cadastrados
- **WHEN** o Administrador solicita a listagem
- **THEN** o sistema exibe 0 usuários

### Requirement: RF05 — Escolher o mecanismo de armazenamento
O sistema DEVE permitir escolher, no início da execução, se os usuários e os restaurantes são armazenados em memória (padrão) ou em arquivo binário, com um arquivo para cada entidade.

**Prioridade:** Essencial
**Casos de uso:** UC05, UC06, UC12, UC14

#### Scenario: Armazenamento padrão em memória
- **WHEN** o sistema é iniciado com `python main.py`, sem a opção `--armazenamento`
- **THEN** o sistema exibe "Armazenamento: memoria"
- **AND** ao encerrar, 0 usuários permanecem gravados

#### Scenario: Armazenamento em arquivo preserva os usuários
- **GIVEN** o sistema foi iniciado com `--armazenamento arquivo` e 1 usuário foi cadastrado
- **WHEN** o sistema é iniciado de novo com `--armazenamento arquivo`
- **THEN** a listagem exibe o mesmo usuário, com o mesmo id, lido de "dados/usuarios.bin"

#### Scenario: Armazenamento em arquivo preserva os restaurantes
- **GIVEN** o sistema foi iniciado com `--armazenamento arquivo` e 1 restaurante foi cadastrado
- **WHEN** o sistema é iniciado de novo com `--armazenamento arquivo`
- **THEN** a listagem de restaurantes exibe o mesmo restaurante, com o mesmo id, lido de "dados/restaurantes.bin"

#### Scenario: Caminhos dos arquivos informados na execução
- **WHEN** o sistema é iniciado com `--armazenamento arquivo --caminho dados/u.bin --caminho-restaurantes dados/r.bin`
- **THEN** os usuários são gravados em "dados/u.bin" e os restaurantes em "dados/r.bin"

#### Scenario: Mecanismo inexistente
- **WHEN** o sistema é iniciado com `--armazenamento xml`
- **THEN** o sistema não inicia e informa "invalid choice: 'xml' (choose from 'memoria', 'arquivo')"

### Requirement: RF06 — Impedir dados duplicados
O sistema NÃO DEVE cadastrar nem atualizar um usuário de modo que seu login ou e-mail pertença a outro usuário, nem um Estudante de modo que sua matrícula ou telefone pertença a outro Estudante. Na atualização, os dados do próprio usuário não são considerados duplicados. A comparação desconsidera maiúsculas/minúsculas e espaços nas pontas.

**Prioridade:** Essencial
**Casos de uso:** UC05, UC08, UC10

#### Scenario: Login já cadastrado
- **GIVEN** já existe um usuário com login "victor"
- **WHEN** o Administrador cadastra outro usuário com login " Victor "
- **THEN** o sistema recusa o cadastro informando "login ja cadastrado"
- **AND** a listagem continua com 1 usuário

#### Scenario: E-mail já cadastrado
- **GIVEN** já existe um usuário com e-mail "victor@ci.ufpb.br"
- **WHEN** o Administrador cadastra outro usuário com o mesmo e-mail
- **THEN** o sistema recusa o cadastro informando "e-mail ja cadastrado"

#### Scenario: Matrícula já cadastrada
- **GIVEN** já existe um Estudante com matrícula "2026001"
- **WHEN** o Administrador cadastra outro Estudante com a matrícula "2026001"
- **THEN** o sistema recusa o cadastro informando "matricula ja cadastrada"

#### Scenario: Atualização mantém os próprios dados únicos
- **GIVEN** o usuário de id 1 tem login "victor", e-mail "victor@ci.ufpb.br" e matrícula "2026001"
- **WHEN** o Administrador atualiza o usuário 1 mantendo esses dados
- **THEN** a atualização é aceita sem informar duplicidade

#### Scenario: Atualização usa dado único de outro usuário
- **GIVEN** o usuário de id 1 tem e-mail "victor@ci.ufpb.br" e o usuário de id 2 tem e-mail "ana@ci.ufpb.br"
- **WHEN** o Administrador tenta atualizar o usuário 1 para usar "ana@ci.ufpb.br"
- **THEN** o sistema recusa a atualização informando "e-mail ja cadastrado"

### Requirement: RF13 — Consultar usuário pelo identificador
O sistema DEVE devolver os dados de um usuário cadastrado a partir do seu identificador.

**Prioridade:** Importante
**Casos de uso:** UC20

#### Scenario: Usuário existente
- **GIVEN** o usuário "victor" está cadastrado com o id 1
- **WHEN** o Administrador consulta o usuário de id 1
- **THEN** o sistema devolve os dados do usuário de id 1

#### Scenario: Usuário inexistente
- **GIVEN** não existe usuário com o id 99
- **WHEN** o Administrador consulta o usuário de id 99
- **THEN** o sistema informa "Usuário com ID '99' não encontrado."

### Requirement: RF14 — Atualizar usuário
O sistema DEVE permitir atualizar nome, login, e-mail, senha e telefone de um usuário cadastrado, aplicando as regras de validação correspondentes e sem alterar seu identificador, perfil ou dados específicos do perfil.

**Prioridade:** Essencial
**Casos de uso:** UC08

#### Scenario: Atualização válida preserva o identificador e os dados do próprio usuário
- **GIVEN** o usuário Estudante de id 1 tem nome "Victor", login "victor", e-mail "victor@ci.ufpb.br", telefone "83999990000" e matrícula "2026001"
- **WHEN** o Administrador atualiza o usuário 1 para nome "Victor Silva" mantendo os demais dados válidos
- **THEN** o sistema atualiza o nome para "Victor Silva"
- **AND** o id continua 1, o perfil continua Estudante e a matrícula continua "2026001"

#### Scenario: Atualização com dados inválidos
- **GIVEN** o usuário de id 1 tem o e-mail "victor@ci.ufpb.br"
- **WHEN** o Administrador tenta atualizar o usuário 1 com um e-mail já pertencente ao usuário de id 2
- **THEN** o sistema recusa a atualização informando "Erros de validação: e-mail ja cadastrado"
- **AND** o usuário de id 1 permanece sem alterações

#### Scenario: Atualização de usuário inexistente
- **GIVEN** não existe usuário com o id 99
- **WHEN** o Administrador tenta atualizar o usuário 99
- **THEN** o sistema informa "Usuário com ID '99' não encontrado."

### Requirement: RF15 — Remover usuário
O sistema DEVE remover um usuário cadastrado a partir do seu identificador.

**Prioridade:** Essencial
**Casos de uso:** UC21

#### Scenario: Remoção de usuário existente
- **GIVEN** existem 2 usuários cadastrados e um deles tem o id 2
- **WHEN** o Administrador remove o usuário de id 2
- **THEN** o usuário de id 2 deixa de ser encontrado
- **AND** a quantidade de usuários cadastrados passa a ser 1

#### Scenario: Remoção de usuário inexistente
- **GIVEN** não existe usuário com o id 99
- **WHEN** o Administrador tenta remover o usuário 99
- **THEN** o sistema informa "Usuário com ID '99' não encontrado."

### Requirement: RF18 — Desfazer a última atualização de usuário
O sistema DEVE permitir ao Administrador desfazer a atualização de usuário concluída com sucesso mais recentemente durante a execução atual. Ao fazê-lo, o sistema DEVE restaurar e persistir o estado do usuário imediatamente anterior à atualização. O sistema DEVE manter disponível somente uma atualização para desfazer.

**Prioridade:** Essencial
**Casos de uso:** UC23

#### Scenario: Desfazer a atualização mais recente
- **GIVEN** o usuário de id 1 tinha o nome "Victor" e a atualização mais recente alterou o nome para "Victor Silva"
- **WHEN** o Administrador solicita o desfazimento da última atualização
- **THEN** o sistema restaura e persiste o nome "Victor" para o usuário de id 1
- **AND** preserva o identificador, o perfil e os dados específicos do perfil
- **AND** não mantém uma atualização disponível para desfazer

#### Scenario: Desfazer quando não há atualização disponível
- **GIVEN** não há atualização concluída disponível para desfazer na execução atual
- **WHEN** o Administrador solicita o desfazimento
- **THEN** o sistema não altera nenhum usuário
- **AND** informa "Aviso: Não há atualização disponível para desfazer."

#### Scenario: Desfazer somente a atualização mais recente
- **GIVEN** o usuário de id 1 foi atualizado com sucesso duas vezes durante a execução atual
- **WHEN** o Administrador solicita o desfazimento
- **THEN** o sistema restaura e persiste o estado do usuário imediatamente anterior à segunda atualização
- **AND** uma nova solicitação de desfazimento não altera o usuário

#### Scenario: Atualização inválida não descarta o histórico válido
- **GIVEN** o usuário de id 1 teve uma atualização concluída com sucesso e uma atualização posterior é recusada por dados inválidos
- **WHEN** o Administrador solicita o desfazimento
- **THEN** o sistema restaura e persiste o estado anterior à última atualização válida
- **AND** mantém disponível somente essa ação até que ela seja utilizada

#### Scenario: Desfazimento persiste em armazenamento de arquivo
- **GIVEN** o sistema usa armazenamento em arquivo e há uma atualização disponível para desfazer
- **WHEN** o Administrador solicita o desfazimento e o sistema é iniciado novamente
- **THEN** o usuário mantém o estado anterior à atualização, lido do arquivo

#### Scenario: Remoção invalida o desfazimento da atualização do mesmo usuário
- **GIVEN** o usuário de id 1 teve uma atualização concluída com sucesso
- **WHEN** o Administrador remove o usuário de id 1
- **THEN** o sistema descarta o comando disponível para desfazer essa atualização
- **AND** uma solicitação de desfazimento não altera nenhum usuário

#### Scenario: Falha ao persistir o desfazimento
- **GIVEN** há uma atualização disponível para desfazer e a gravação do arquivo falha
- **WHEN** o Administrador solicita o desfazimento
- **THEN** o sistema informa a falha de persistência e mantém o estado atualizado
- **AND** mantém disponível o desfazimento para uma nova tentativa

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
