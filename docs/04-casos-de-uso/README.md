# Diagramas de Casos de Uso

> Convenção de leitura (o Mermaid não tem notação nativa de casos de uso):
> - **Retângulos** são atores; **elipses** (formato arredondado) são casos de uso.
> - Seta contínua (`──►`): associação ator ↔ caso de uso.
> - Seta tracejada com `«include»`: o caso de uso de origem **sempre** executa o de destino.
> - Seta tracejada com `«extend»`: o caso de uso de origem **pode** estender o de destino sob uma condição.

Perfis de usuário do sistema:

| Ator | Descrição |
|------|-----------|
| **Estudante** | Aluno do CI que consulta cardápios e agenda almoços. Faz o próprio cadastro (com matrícula). |
| **Gestor de Restaurante** | Funcionário/responsável de um restaurante parceiro. Publica cardápios e gerencia os pedidos. É cadastrado por um administrador. |
| **Administrador** | Mantém usuários e restaurantes do sistema. |
| **Gateway de Pagamento** | Sistema externo que processa e estorna os pagamentos feitos pelo aplicativo (PIX ou cartão). Não participa do gerenciamento de usuários, por isso só aparece na visão geral. |

---

## 1. Gerenciamento de Usuários (CRUD — Sprint 1 e Sprint 3)

Os casos ⭐ UC05 e UC06 correspondem à **Sprint 1** (cadastro e listagem).
Os casos ⭐ UC08, UC20 e UC21 registram as operações de edição, consulta por
identificador e remoção de usuários concluídas na **Sprint 3**. O UC23 registra
o desfazimento da atualização mais recente, introduzido na **Sprint 5**. Com
UC05 e UC06, esses casos documentam o gerenciamento de usuários. Não há telas
web dedicadas. O cenário em `main.py` demonstra o cadastro, a atualização, o
desfazimento e a remoção de usuários, além da listagem no relatório final. A
consulta individual UC20 está disponível pela fachada, mas não é exercitada
por esse cenário. No CRUD de restaurantes, o cenário demonstra cadastro,
remoção e listagem final; consulta e atualização estão disponíveis pela
fachada, mas não são exercitadas pela CLI. As descrições dos casos de uso
selecionados estão em
[casos de uso detalhados](./detalhados.md).

```mermaid
%%{init: {"flowchart": {"useMaxWidth": false}, "class": {"useMaxWidth": false}, "sequence": {"useMaxWidth": false}, "state": {"useMaxWidth": false}}}%%
flowchart LR
    estudante["🧑‍🎓 Estudante"]
    gestor["🧑‍🍳 Gestor de Restaurante"]
    admin["🛡️ Administrador"]

    subgraph sistema["Sistema de Agendamento de Almoços — Gerenciamento de Usuários"]
        UC01(["Cadastrar-se como Estudante"])
        UC02(["Autenticar-se"])
        UC03(["Editar Perfil"])
        UC04(["Alterar Senha"])
        UC05(["⭐ Cadastrar Usuário"])
        UC06(["⭐ Listar Usuários"])
        UC07(["🆕 Filtrar Usuários por Perfil/Status"])
        UC08(["⭐ Editar Usuário"])
        UC09(["Ativar/Desativar Usuário"])
        UC10(["Validar Dados do Usuário"])
        UC11(["Vincular Gestor a Restaurante"])
        UC20(["⭐ Consultar Usuário"])
        UC21(["⭐ Remover Usuário"])
        UC23(["⭐ Desfazer Atualização de Usuário"])
    end

    estudante --> UC01
    estudante --> UC02
    estudante --> UC03
    estudante --> UC04

    gestor --> UC02
    gestor --> UC03
    gestor --> UC04

    admin --> UC02
    admin --> UC05
    admin --> UC06
    admin --> UC08
    admin --> UC09
    admin --> UC20
    admin --> UC21
    admin --> UC23

    UC01 -. "«include»" .-> UC10
    UC05 -. "«include»" .-> UC10
    UC08 -. "«include»" .-> UC10
    UC11 -. "«extend»<br/>(perfil = Gestor)" .-> UC05
    UC07 -. "«extend»" .-> UC06
    UC09 -. "«extend»" .-> UC06
```

| Caso de uso | Resumo |
|-------------|--------|
| **Cadastrar-se como Estudante** | Estudante informa nome, e-mail, telefone e senha. Conta criada com status `ATIVO`. |
| ⭐ **Cadastrar Usuário** | Administrador cadastra usuário de qualquer perfil (Estudante, Gestor de Restaurante ou Administrador). Se for Gestor, vincula-o a um restaurante. |
| ⭐ **Listar Usuários** | Administrador visualiza todos os usuários cadastrados (nome, e-mail, perfil, status). Pode filtrar e, a partir da lista, ativar/desativar. |
| ⭐ **UC08 Editar Usuário** | Administrador atualiza nome, login, e-mail, senha e telefone, mantendo o identificador, o perfil e os dados específicos do perfil; a validação ignora os dados únicos do próprio usuário. |
| **UC10 Validar Dados do Usuário** | Verifica campos obrigatórios, formato de e-mail, e-mail único e telefone único (Estudante), tanto no cadastro quanto na edição. |
| ⭐ **UC20 Consultar Usuário** | Administrador consulta os dados de um usuário pelo identificador; informa quando o usuário não existe. |
| ⭐ **UC21 Remover Usuário** | Administrador remove um usuário pelo identificador; informa quando o usuário não existe. |
| ⭐ **UC23 Desfazer Atualização de Usuário** | Administrador restaura o estado anterior à atualização concluída com sucesso mais recente; só há um desfazimento disponível e, sem atualização no histórico, os usuários permanecem inalterados. |

---

## 2. Gerenciamento de Restaurantes (CRUD)

O Administrador mantém os restaurantes disponíveis no sistema. O cadastro usa os dados definidos para `Restaurante` em [08-projeto.md](../08-projeto.md): nome, descrição, localização, telefone e horário limite para agendamento. O sistema gera o identificador e a data de cadastro, e inicia o restaurante com status `ATIVO`.

Como foi dito anteriomente, As descrições completas de **UC12** e **UC16** estão em
[casos de uso detalhados](./detalhados.md).

Casos de uso marcados com ⭐ fazem parte da **Sprint 3** (CRUD de restaurantes e resumo de entidades pela fachada); os marcados com 🆕 fazem parte do **projeto final**.

```mermaid
%%{init: {"flowchart": {"useMaxWidth": false}, "class": {"useMaxWidth": false}, "sequence": {"useMaxWidth": false}, "state": {"useMaxWidth": false}}}%%
flowchart LR
    admin["🛡️ Administrador"]
    gestor["🧑‍🍳 Gestor de Restaurante"]

    subgraph sistema["Sistema de Agendamento de Almoços — Gerenciamento de Restaurantes"]
        UC12(["⭐ Cadastrar Restaurante"])
        UC13(["⭐ Consultar Restaurante"])
        UC14(["⭐ Listar Restaurantes"])
        UC15(["⭐ Atualizar Restaurante"])
        UC16(["⭐ Remover Restaurante"])
        UC17(["⭐ Consultar Resumo de Entidades"])
        UC18(["Validar Dados do Restaurante"])
        UC19(["Verificar Gestores Vinculados"])
        UC24(["🆕 Desfazer Atualização de Restaurante"])
        UC25(["🆕 Ativar/Desativar Restaurante"])
        UC26(["🆕 Consultar Notificações"])
        UC27(["🆕 Filtrar Restaurantes por Status"])
    end

    admin --> UC12
    admin --> UC13
    admin --> UC14
    admin --> UC15
    admin --> UC16
    admin --> UC17
    admin --> UC24
    admin --> UC25
    gestor --> UC26

    UC27 -. "«extend»" .-> UC14

    UC12 -. "«include»" .-> UC18
    UC15 -. "«include»" .-> UC18
    UC16 -. "«include»" .-> UC19
```

| Caso de uso | Regra | Requisito |
|-------------|-------|-----------|
| ⭐ **UC12 Cadastrar Restaurante** | Administrador informa nome, localização, telefone e horário limite (obrigatórios) e, opcionalmente, a descrição. O sistema gera o id e a data de cadastro e inicia o restaurante como `ATIVO`. | RF07 |
| ⭐ **UC13 Consultar Restaurante** | Administrador consulta um restaurante pelo identificador. | RF08 |
| ⭐ **UC14 Listar Restaurantes** | Administrador visualiza todos os restaurantes, na ordem de cadastro. | RF09 |
| ⭐ **UC15 Atualizar Restaurante** | Administrador altera os dados do restaurante, sem modificar o identificador nem a data de cadastro. | RF10 |
| ⭐ **UC16 Remover Restaurante** | A remoção é recusada enquanto houver um `GestorRestaurante` vinculado ao restaurante (UC19). O gestor deve ser desvinculado antes. | RF11 |
| ⭐ **UC17 Consultar Resumo de Entidades** | Administrador vê a quantidade de usuários, de restaurantes e o total de entidades cadastradas. | RF12 |
| **UC18 Validar Dados do Restaurante** | Verifica os campos obrigatórios e o horário limite, no cadastro e na atualização. | RF07, RF10 |
| **UC19 Verificar Gestores Vinculados** | Antes de remover, verifica se algum `GestorRestaurante` aponta para o restaurante. | RF11 |
| 🆕 **UC24 Desfazer Atualização de Restaurante** | Administrador desfaz a última atualização de restaurante concluída na execução atual (Command + Memento). | RF19 |
| 🆕 **UC25 Ativar/Desativar Restaurante** | Administrador desativa um restaurante ativo ou ativa um inativo ou pendente. Só restaurante ativo aceita novo gestor (State). | RF20 |
| 🆕 **UC26 Consultar Notificações** | Gestor de Restaurante consulta os avisos gerados quando o restaurante ao qual está vinculado é atualizado, ativado, desativado, removido ou tem a atualização desfeita (Observer). | RF21 |
| 🆕 **UC27 Filtrar Restaurantes por Status** | Estende a listagem (UC14) com um critério de status escolhido pelo Administrador (Strategy). | RF23 |

Cada `GestorRestaurante` deve referenciar um restaurante existente. A associação é validada ao cadastrar o gestor (UC11, RF01), evitando referências a restaurantes inexistentes.

---

## 3. Relatórios de Acesso (Sprint 4)

O UC22 e os requisitos RF16 e RF17 foram introduzidos na change OpenSpec
[relatorio-de-acessos](../../openspec/changes/archive/2026-11-11-relatorio-de-acessos/proposal.md)
e estão na especificação canônica de
[relatórios de acesso](../../openspec/specs/relatorios-de-acesso/spec.md).
Casos de uso marcados com ⭐ fazem parte da **Sprint 4**. O relatório é
calculado sobre os registros de acesso disponíveis, sem filtro de período, e
está disponível pela fachada; o cenário em `main.py` demonstra a geração em
CSV e HTML e a recusa de um formato não suportado. A captura dos registros
ficou fora dessa change e não existe no código, por isso em execução normal o
relatório sai com totais zero. Como o projeto não tem autenticação, o perfil
de quem pede o relatório não é verificado; a restrição ao Administrador é
premissa.

```mermaid
%%{init: {"flowchart": {"useMaxWidth": false}, "class": {"useMaxWidth": false}, "sequence": {"useMaxWidth": false}, "state": {"useMaxWidth": false}}}%%
flowchart LR
    admin["🛡️ Administrador"]

    subgraph sistema["Sistema de Agendamento de Almoços — Relatórios de Acesso"]
        UC22(["⭐ Consultar Relatório de Acessos"])
    end

    admin --> UC22
```

| Caso de uso | Regra | Requisito |
|-------------|-------|-----------|
| ⭐ **UC22 Consultar Relatório de Acessos** | Administrador consulta o total de acessos, a quantidade de usuários distintos e os acessos por usuário (id, login e perfil, sem senha nem e-mail), em HTML ou CSV. Registros de usuários removidos continuam contando, com login e perfil indicados como "usuário removido". | RF16, RF17 |

---

## 4. Visão Geral do Sistema

A principal regra de negócio está no fluxo de agendamento: **o estudante só agenda para datas cobertas por um cardápio publicado** (diário ou semanal), e o restaurante pode **informar indisponibilidade no próprio dia**, o que cancela os agendamentos afetados e notifica os estudantes. 

```mermaid
%%{init: {"flowchart": {"useMaxWidth": false}, "class": {"useMaxWidth": false}, "sequence": {"useMaxWidth": false}, "state": {"useMaxWidth": false}}}%%
flowchart LR
    estudante["🧑‍🎓 Estudante"]
    gestor["🧑‍🍳 Gestor de Restaurante"]
    admin["🛡️ Administrador"]
    gateway["💳 Gateway de Pagamento"]

    subgraph sistema["Sistema de Agendamento de Almoços"]

        subgraph acesso["Acesso"]
            UC_Cadastro(["Cadastrar-se como Estudante (UC01)"])
            UC_Login(["Autenticar-se (UC02)"])
            UC_EditarPerfil(["Editar Perfil (UC03)"])
            UC_AlterarSenha(["Alterar Senha (UC04)"])
        end

        subgraph estudanteUC["Estudante"]
            UC_ConsultarCardapio(["Consultar Cardápios Publicados<br/>(dia/semana)"])
            UC_DetalhesPrato(["Visualizar Detalhes do Prato"])
            UC_Agendar(["Agendar Almoço"])
            UC_SelecionarData(["Selecionar Data Disponível"])
            UC_EscolherPratos(["Escolher Pratos e Quantidades"])
            UC_Pagar(["Realizar Pagamento"])
            UC_Acompanhar(["Acompanhar Pedido"])
            UC_Cancelar(["Cancelar Agendamento"])
            UC_Historico(["Consultar Histórico"])
            UC_Notificacoes(["Visualizar Notificações"])
        end

        subgraph restauranteUC["Gestor de Restaurante"]
            UC_DadosRest(["Gerenciar Dados do Restaurante"])
            UC_Pratos(["Gerenciar Pratos"])
            UC_Publicar(["Publicar Cardápio<br/>(diário ou semanal)"])
            UC_Periodo(["Definir Período e Pratos por Dia"])
            UC_Indisponivel(["Informar Indisponibilidade no Dia"])
            UC_CancelarAfetados(["Cancelar Agendamentos Afetados"])
            UC_Notificar(["Notificar Estudantes"])
            UC_PedidosDia(["Visualizar Agendamentos do Dia"])
            UC_Status(["Atualizar Status do Pedido"])
            UC_Pagamentos(["Consultar Pagamentos"])
            UC_Dinheiro(["Registrar Pagamento em Dinheiro"])
        end

        subgraph adminUC["Administrador"]
            UC_Relatorios(["Consultar Relatórios"])
            UC_CadastrarUsuario(["Cadastrar Usuário (UC05)"])
            UC_ListarUsuarios(["Listar Usuários (UC06)"])
            UC_FiltrarUsuarios(["Filtrar Usuários (UC07)"])
            UC_EditarUsuario(["Editar Usuário (UC08)"])
            UC_AtivarDesativar(["Ativar/Desativar Usuário (UC09)"])
            UC_ValidarUsuario(["Validar Dados do Usuário (UC10)"])
            UC_VincularGestor(["Vincular Gestor a Restaurante (UC11)"])
            UC_ConsultarUsuario(["Consultar Usuário (UC20)"])
            UC_RemoverUsuario(["Remover Usuário (UC21)"])
            UC_DesfazerAtualizacao(["Desfazer Atualização de Usuário (UC23)"])
            UC12(["Cadastrar Restaurante (UC12)"])
            UC13(["Consultar Restaurante (UC13)"])
            UC14(["Listar Restaurantes (UC14)"])
            UC15(["Atualizar Restaurante (UC15)"])
            UC16(["Remover Restaurante (UC16)"])
            UC17(["Consultar Resumo de Entidades (UC17)"])
            UC18(["Validar Dados do Restaurante (UC18)"])
            UC19(["Verificar Gestores Vinculados (UC19)"])
            UC22(["Consultar Relatório de Acessos (UC22)"])
        end

        subgraph pagamentoUC["Pagamento"]
            UC_Processar(["Processar Pagamento"])
            UC_Estornar(["Estornar Pagamento"])
        end
    end

    %% Estudante
    estudante --> UC_Cadastro
    estudante --> UC_Login
    estudante --> UC_EditarPerfil
    estudante --> UC_AlterarSenha
    estudante --> UC_ConsultarCardapio
    estudante --> UC_Agendar
    estudante --> UC_Acompanhar
    estudante --> UC_Historico
    estudante --> UC_Notificacoes

    UC_DetalhesPrato -. "«extend»" .-> UC_ConsultarCardapio
    UC_Agendar -. "«include»" .-> UC_SelecionarData
    UC_Agendar -. "«include»" .-> UC_EscolherPratos
    UC_Agendar -. "«include»" .-> UC_Pagar
    UC_Cancelar -. "«extend»<br/>(antes do horário limite)" .-> UC_Acompanhar

    %% Gestor de Restaurante
    gestor --> UC_Login
    gestor --> UC_EditarPerfil
    gestor --> UC_AlterarSenha
    gestor --> UC_DadosRest
    gestor --> UC_Pratos
    gestor --> UC_Publicar
    gestor --> UC_Indisponivel
    gestor --> UC_PedidosDia
    gestor --> UC_Pagamentos

    UC_Publicar -. "«include»" .-> UC_Periodo
    UC_Indisponivel -. "«include»" .-> UC_CancelarAfetados
    UC_CancelarAfetados -. "«include»" .-> UC_Notificar
    UC_Status -. "«extend»" .-> UC_PedidosDia
    UC_Dinheiro -. "«extend»<br/>(retirada paga em dinheiro)" .-> UC_Status

    %% Administrador
    admin --> UC_Login
    admin --> UC_Relatorios
    admin --> UC_CadastrarUsuario
    admin --> UC_ListarUsuarios
    admin --> UC_EditarUsuario
    admin --> UC_AtivarDesativar
    admin --> UC_ConsultarUsuario
    admin --> UC_RemoverUsuario
    admin --> UC_DesfazerAtualizacao
    admin --> UC12
    admin --> UC13
    admin --> UC14
    admin --> UC15
    admin --> UC16
    admin --> UC17
    admin --> UC22

    UC_CadastrarUsuario -. "«include»" .-> UC_ValidarUsuario
    UC_EditarUsuario -. "«include»" .-> UC_ValidarUsuario
    UC_FiltrarUsuarios -. "«extend»" .-> UC_ListarUsuarios
    UC_AtivarDesativar -. "«extend»" .-> UC_ListarUsuarios
    UC_VincularGestor -. "«extend»<br/>(perfil = Gestor)" .-> UC_CadastrarUsuario
    UC_Cadastro -. "«include»" .-> UC_ValidarUsuario
    UC12 -. "«include»" .-> UC18
    UC15 -. "«include»" .-> UC18
    UC16 -. "«include»" .-> UC19

    %% Pagamento
    UC_Pagar -. "«include»<br/>(PIX ou cartão)" .-> UC_Processar
    UC_CancelarAfetados -. "«include»<br/>(se já pago)" .-> UC_Estornar
    UC_Cancelar -. "«include»<br/>(se já pago)" .-> UC_Estornar
    UC_Processar --> gateway
    UC_Estornar --> gateway
```

O diagrama inclui os casos especializados de cadastro, consulta e listagem de
usuários, edição, desfazimento de atualização e remoção de usuários, validação
e resumo, o relatório de acessos (UC22), além dos fluxos de estudante,
gestor, pagamento e notificações. Os diagramas de usuários, restaurantes e
relatórios de acesso acima detalham seus respectivos subconjuntos.

### Descrição dos casos de uso ligados às regras de agendamento

#### Publicar Cardápio (diário ou semanal)
- **Ator:** Gestor de Restaurante
- **Pré-condição:** gestor autenticado; restaurante `ATIVO`; pratos cadastrados.
- **Fluxo principal:**
  1. Gestor escolhe o tipo de cardápio: **diário** (uma data) ou **semanal** (intervalo de datas).
  2. Para cada dia do período, seleciona os pratos oferecidos e, opcionalmente, a quantidade máxima.
  3. Sistema valida que não há outro cardápio publicado sobrepondo as mesmas datas.
  4. Gestor publica. O cardápio passa a `PUBLICADO` e as datas ficam disponíveis para agendamento.
- **Pós-condição:** estudantes conseguem agendar para as datas do período.

#### Agendar Almoço
- **Ator:** Estudante
- **Pré-condição:** estudante autenticado; existe cardápio `PUBLICADO` cobrindo ao menos uma data futura (ou a data de hoje antes do horário limite).
- **Fluxo principal:**
  1. Estudante escolhe o restaurante.
  2. Sistema exibe **somente** as datas cobertas pelo cardápio publicado e ainda dentro da janela de agendamento.
  3. Estudante escolhe a data e os pratos disponíveis naquele dia, com quantidades.
  4. Estudante seleciona a forma de pagamento (PIX, cartão ou dinheiro na retirada) e confirma.
  5. Sistema reserva as quantidades e registra o pedido para aquela data.
  6. Para PIX ou cartão, o pagamento é enviado ao Gateway de Pagamento; quando aprovado, o pedido passa a `AGENDADO`.
- **Fluxos alternativos:**
  - *2a.* Não há cardápio publicado → sistema informa que ainda não há datas disponíveis.
  - *3a.* Prato esgotado/indisponível na data → não pode ser selecionado.
  - *4a.* Estudante escolhe **dinheiro**: o pedido passa direto a `AGENDADO`, sem passar pelo gateway, com pagamento `PENDENTE`. O gestor registra o recebimento no momento da retirada.
  - *6a.* Pagamento recusado → pedido permanece `AGUARDANDO_PAGAMENTO` e as reservas são liberadas após o prazo.

#### Informar Indisponibilidade no Dia
- **Ator:** Gestor de Restaurante
- **Pré-condição:** cardápio `PUBLICADO` cobrindo a data.
- **Fluxo principal:**
  1. Gestor seleciona a data e marca um prato (ou o dia inteiro) como indisponível, informando o motivo.
  2. Sistema identifica os pedidos daquela data que contêm os itens afetados e ainda não foram finalizados.
  3. Sistema cancela esses pedidos com o motivo informado e solicita estorno dos que já foram pagos.
  4. Sistema notifica cada estudante afetado.
- **Pós-condição:** itens ficam `INDISPONIVEL`; novos agendamentos para eles são bloqueados.

## Rastreabilidade dos requisitos funcionais

A tabela relaciona os requisitos funcionais às suas realizações em casos de
uso. RF05 é transversal: a escolha do armazenamento ocorre na inicialização e
seus efeitos são observáveis nos casos de uso de cadastro e listagem das duas
entidades. RF16–RF18 estão implementados e especificados canonicamente em
[relatórios de acesso](../../openspec/specs/relatorios-de-acesso/spec.md) e
[usuários](../../openspec/specs/usuarios/spec.md); as changes correspondentes
foram arquivadas.

| Requisito | Casos de uso relacionados |
|-----------|---------------------------|
| RF01 — Cadastrar usuário | UC01, UC05, UC11 |
| RF02 — Regras de login | UC10 |
| RF03 — Regras de senha | UC10 |
| RF04 — Listar usuários | UC06 |
| RF05 — Escolher o mecanismo de armazenamento | UC05, UC06, UC12, UC14 |
| RF06 — Impedir dados duplicados | UC05, UC08, UC10 |
| RF07 — Cadastrar restaurante | UC12, UC18 |
| RF08 — Consultar restaurante pelo identificador | UC13 |
| RF09 — Listar restaurantes | UC14 |
| RF10 — Atualizar restaurante | UC15, UC18 |
| RF11 — Remover restaurante | UC16, UC19 |
| RF12 — Exibir resumo de entidades cadastradas | UC17 |
| RF13 — Consultar usuário pelo identificador | UC20 |
| RF14 — Atualizar usuário | UC08 |
| RF15 — Remover usuário | UC21 |
| RF16 — Consultar estatísticas de acesso | UC22 |
| RF17 — Gerar relatório de acessos em HTML ou CSV | UC22 |
| RF18 — Desfazer a última atualização de usuário | UC23 |
| RF19 — Desfazer a última atualização de restaurante | UC24 |
| RF20 — Ativar e desativar restaurante | UC25, UC11 |
| RF21 — Notificar gestores sobre mudanças no restaurante | UC26, UC15, UC16, UC24, UC25 |
| RF22 — Filtrar usuários por perfil ou status | UC07, UC06 |
| RF23 — Filtrar restaurantes por status | UC27, UC14 |

As descrições normativas e os cenários de cada requisito estão nas
[especificações OpenSpec](../../openspec/specs/).
