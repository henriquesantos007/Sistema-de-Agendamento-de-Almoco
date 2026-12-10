# Projeto Final — Modelo C4 e Padrões de Projeto

Este documento apresenta a arquitetura final do Sistema de Agendamento de Almoço CI nos quatro níveis do **modelo C4**: contexto, contêineres, componentes e código. No nível de código está o **diagrama de classes final**. Em todos os níveis, **cada padrão de projeto tem uma cor**, indicada na legenda abaixo. No diagrama de classes, cada classe também traz o padrão e o papel que desempenha entre `« »`, para que a leitura não dependa só da cor.

Ao final há uma seção para cada padrão com o **nome**, a **lista de classes** e o **objetivo de uso no projeto**. As decisões estão registradas nos ADRs de [07-arquitetura](./07-arquitetura/README.md), e os requisitos, nas [especificações OpenSpec](../openspec/specs/).

## Legenda de cores

| Cor | Padrão | Origem |
|-----|--------|--------|
| 🟥 Vermelho `#fecaca` | Facade + Singleton | Sprint 3 |
| 🟦 Índigo `#c7d2fe` | Repository | Sprint 4 |
| 🟪 Violeta `#ddd6fe` | Abstract Factory | Sprint 4 |
| 🟧 Laranja `#fed7aa` | Factory Method | Sprint 4 |
| 🟩 Lima `#d9f99d` | Adapter | Sprint 4 |
| 🩷 Fúcsia `#f5d0fe` | Template Method | Sprint 4 |
| 🟨 Âmbar `#fde68a` | Command | Sprint 5 |
| 🌸 Rosa `#fbcfe8` | Memento | Sprint 5 |
| 💚 Verde `#bbf7d0` | **State** | Sprint 6 |
| 🩵 Turquesa `#99f6e4` | **Observer** | Sprint 6 |
| 💧 Azul-claro `#bae6fd` | **Strategy** | Sprint 6 |
| 🟫 Pedra `#e7e5e4` | Composite | Revisão (projeto final) |
| ⬜ Branco | Sem padrão (apoio) | — |

```mermaid
%%{init: {"flowchart": {"useMaxWidth": false}}}%%
flowchart LR
    F["Facade + Singleton"]:::facade
    R["Repository"]:::repository
    AF["Abstract Factory"]:::abstractfactory
    FM["Factory Method"]:::factorymethod
    AD["Adapter"]:::adapter
    TM["Template Method"]:::template
    CO["Command"]:::command
    ME["Memento"]:::memento
    ST["State"]:::state
    OB["Observer"]:::observer
    SG["Strategy"]:::strategy
    CP["Composite"]:::composite

    classDef facade fill:#fecaca,stroke:#b91c1c,stroke-width:2px,color:#111
    classDef repository fill:#c7d2fe,stroke:#4338ca,stroke-width:2px,color:#111
    classDef abstractfactory fill:#ddd6fe,stroke:#6d28d9,stroke-width:2px,color:#111
    classDef factorymethod fill:#fed7aa,stroke:#c2410c,stroke-width:2px,color:#111
    classDef adapter fill:#d9f99d,stroke:#4d7c0f,stroke-width:2px,color:#111
    classDef template fill:#f5d0fe,stroke:#a21caf,stroke-width:2px,color:#111
    classDef command fill:#fde68a,stroke:#b45309,stroke-width:2px,color:#111
    classDef memento fill:#fbcfe8,stroke:#be185d,stroke-width:2px,color:#111
    classDef state fill:#bbf7d0,stroke:#15803d,stroke-width:2px,color:#111
    classDef observer fill:#99f6e4,stroke:#0f766e,stroke-width:2px,color:#111
    classDef strategy fill:#bae6fd,stroke:#0369a1,stroke-width:2px,color:#111
    classDef composite fill:#e7e5e4,stroke:#44403c,stroke-width:2px,color:#111
```

---

## Nível 1 — Contexto

Quem usa o sistema e com quais sistemas externos ele se relaciona. Os elementos marcados como *previsto* constam no documento de visão, mas ainda não foram implementados.

```mermaid
C4Context
    title Nível 1 — Contexto do Sistema de Agendamento de Almoço CI

    Person(admin, "Administrador", "Mantém usuários e restaurantes, desfaz atualizações e consulta relatórios.")
    Person(gestor, "Gestor de Restaurante", "Recebe notificações sobre o restaurante ao qual está vinculado.")
    Person(estudante, "Estudante", "Cadastrado pelo Administrador; agendará almoços (previsto).")

    System(sistema, "Sistema de Agendamento de Almoço CI", "Aplicação Python de linha de comando: usuários, restaurantes, notificações e relatórios de acesso.")

    System_Ext(arquivos, "Sistema de arquivos", "Guarda os dados quando o armazenamento em arquivo é escolhido.")
    System_Ext(gateway, "Gateway de Pagamento", "Processará pagamentos por PIX e cartão (previsto).")

    Rel(admin, sistema, "Opera pelos menus", "terminal")
    Rel(gestor, sistema, "Consulta notificações", "terminal")
    Rel(estudante, sistema, "Agendará almoços", "previsto")
    Rel(sistema, arquivos, "Lê e grava dados", "pickle e JSON Lines")
    Rel(sistema, gateway, "Solicitará pagamentos", "previsto")

    UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

## Nível 2 — Contêineres

O sistema roda em um único processo Python. Os dados ficam em memória ou em arquivos, conforme a opção `--armazenamento` escolhida ao iniciar.

```mermaid
C4Container
    title Nível 2 — Contêineres

    Person(admin, "Administrador")
    Person(gestor, "Gestor de Restaurante")

    System_Boundary(sistema, "Sistema de Agendamento de Almoço CI") {
        Container(app, "Aplicação CLI", "Python 3.10+, biblioteca padrão", "main.py e source/: apresentação, aplicação, domínio e infraestrutura no mesmo processo.")
        ContainerDb(dados, "Arquivos de dados", "pickle e JSON Lines", "dados/usuarios.bin, dados/restaurantes.bin e dados/acessos.jsonl (modo arquivo).")
        Container(log, "Log da aplicação", "módulo logging", "Eventos operacionais, sem senhas nem dados pessoais.")
    }

    Rel(admin, app, "Usa", "terminal")
    Rel(gestor, app, "Consulta notificações", "terminal")
    Rel(app, dados, "Lê e grava", "escrita atômica")
    Rel(app, log, "Registra eventos", "Adapter")

    UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

## Nível 3 — Componentes

Os componentes da **Aplicação CLI**, coloridos pelo padrão que implementam.

```mermaid
C4Component
    title Nível 3 — Componentes da Aplicação CLI

    Person(admin, "Administrador")
    ContainerDb(dados, "Arquivos de dados", "pickle e JSON Lines")

    Container_Boundary(app, "Aplicação CLI") {
        Component(cli, "CLI", "source/apresentacao/cli", "Menus, leitura das entradas e roteiro de demonstração.")
        Component(main, "Composição", "main.py", "Escolhe a fábrica de repositórios e obtém a fachada.")
        Component(fachada, "Fachada", "FacadeSingletonController", "Ponto único de acesso às operações de negócio.")
        Component(comandos, "Comandos", "InvocadorComandos, ZeladorMementos e comandos", "Toda escrita da fachada; atualizações desfazíveis.")
        Component(controladores, "Controladores", "ControladorUsuario e ControladorRestaurante", "Regras de aplicação de cada entidade.")
        Component(validadores, "Validadores", "ValidadorUsuario e validadores", "Composição de regras de validação.")
        Component(fabricausuario, "Fábrica de usuários", "FabricaUsuario", "Cria o tipo de usuário pelo perfil.")
        Component(eventos, "Eventos e notificações", "PublicadorEventosRestaurante e observadores", "Avisa gestores e registra no log.")
        Component(filtros, "Filtros", "EstrategiaFiltro e estratégias", "Critérios de listagem.")
        Component(relatorios, "Relatórios", "TemplateRelatorioAcesso, HTML e CSV", "Estatísticas de acesso.")
        Component(memento, "Memento do domínio", "MementoEntidade e mementos", "Snapshot para desfazer.")
        Component(estado, "Estado do restaurante", "EstadoRestaurante e estados", "Transições de status.")
        Component(contratos, "Contratos de repositório", "RepositorioUsuarios, RepositorioRestaurantes, RepositorioAcessos", "Interfaces do domínio.")
        Component(repositorios, "Repositórios", "memória e arquivo", "Implementações dos contratos.")
        Component(fabricas, "Fábricas de repositórios", "FabricaRepositorios", "Família memória ou arquivo.")
        Component(adapter, "Adaptador de log", "AdaptadorLogging", "Adapta o módulo logging ao LoggerAplicacao.")
    }

    Rel(admin, cli, "Usa")
    Rel(main, fabricas, "Escolhe")
    Rel(cli, fachada, "Chama")
    Rel(fachada, comandos, "Entrega cada escrita")
    Rel(comandos, memento, "Guarda e restaura")
    Rel(comandos, controladores, "Executam")
    Rel(fachada, controladores, "Consultas")
    Rel(controladores, validadores, "Valida")
    Rel(controladores, fabricausuario, "Cria usuários")
    Rel(controladores, eventos, "Publica")
    Rel(controladores, filtros, "Filtra")
    Rel(controladores, estado, "Ativa e desativa")
    Rel(controladores, contratos, "Usa")
    Rel(fachada, relatorios, "Gera")
    Rel(repositorios, contratos, "Implementa")
    Rel(fabricas, repositorios, "Cria")
    Rel(repositorios, dados, "Lê e grava")
    Rel(eventos, adapter, "Registra no log")

    UpdateElementStyle(fachada, $bgColor="#fecaca", $fontColor="#111111", $borderColor="#b91c1c")
    UpdateElementStyle(comandos, $bgColor="#fde68a", $fontColor="#111111", $borderColor="#b45309")
    UpdateElementStyle(memento, $bgColor="#fbcfe8", $fontColor="#111111", $borderColor="#be185d")
    UpdateElementStyle(validadores, $bgColor="#e7e5e4", $fontColor="#111111", $borderColor="#44403c")
    UpdateElementStyle(fabricausuario, $bgColor="#fed7aa", $fontColor="#111111", $borderColor="#c2410c")
    UpdateElementStyle(eventos, $bgColor="#99f6e4", $fontColor="#111111", $borderColor="#0f766e")
    UpdateElementStyle(filtros, $bgColor="#bae6fd", $fontColor="#111111", $borderColor="#0369a1")
    UpdateElementStyle(relatorios, $bgColor="#f5d0fe", $fontColor="#111111", $borderColor="#a21caf")
    UpdateElementStyle(estado, $bgColor="#bbf7d0", $fontColor="#111111", $borderColor="#15803d")
    UpdateElementStyle(contratos, $bgColor="#c7d2fe", $fontColor="#111111", $borderColor="#4338ca")
    UpdateElementStyle(repositorios, $bgColor="#c7d2fe", $fontColor="#111111", $borderColor="#4338ca")
    UpdateElementStyle(fabricas, $bgColor="#ddd6fe", $fontColor="#111111", $borderColor="#6d28d9")
    UpdateElementStyle(adapter, $bgColor="#d9f99d", $fontColor="#111111", $borderColor="#4d7c0f")
    UpdateLayoutConfig($c4ShapeInRow="4", $c4BoundaryInRow="1")
```

## Nível 4 — Código: diagrama de classes final

As classes estão agrupadas por camada. Para o diagrama continuar legível, ele omite as exceções, os enums e os objetos de dados (`DadosUsuario`, `DadosRestaurante`, `Notificacao`, `EventoRestaurante`, `Documento`), detalhados em [08-projeto.md](./08-projeto.md). Quando uma classe tem papel em mais de um padrão, ela leva a cor do padrão principal, e o estereótipo lista todos.

```mermaid
%%{init: {"class": {"useMaxWidth": false}}}%%
classDiagram
    direction TB

    namespace Apresentacao {
        class CLI {
            <<módulos source/apresentacao/cli>>
            +menu_principal(fachada)
            +executar_demonstracao(fachada)
        }
        class Main {
            <<main.py: composição>>
            +escolher_fabrica(argumentos) FabricaRepositorios
        }
    }

    namespace Aplicacao {
        class FacadeSingletonController {
            <<Facade + Singleton + Command: Client>>
            -_instancia$
            +obter_instancia(...)$ FacadeSingletonController
            +atualizar_usuario(id, dados)
            +desfazer_ultima_atualizacao_usuario() bool
            +atualizar_restaurante(id, dados)
            +desfazer_ultima_atualizacao_restaurante() bool
            +ativar_restaurante(id)
            +desativar_restaurante(id)
            +listar_usuarios(filtro)
            +listar_restaurantes(filtro)
            +listar_notificacoes(usuario_id)
            +contar_total_entidades() int
            +gerar_relatorio_acessos(formato)
        }
        class InvocadorComandos {
            <<Command: Invoker>>
            +executar(comando)
            +desfazer_ultimo(chave) bool
            +descartar_historico(chave, alvo_id)
        }
        class ZeladorMementos {
            <<Memento: Caretaker>>
            +guardar(comando, memento)
            +consultar(chave)
            +descartar_alvo(chave, alvo_id)
        }
        class Comando {
            <<Command: interface>>
            +executar()*
        }
        class ComandoDesfazivel {
            <<Command: interface desfazível>>
            +chave_historico
            +alvo_id*
            +capturar_memento()* MementoEntidade
            +desfazer(memento)*
        }
        class ComandoAtualizarUsuario {
            <<Command concreto desfazível>>
        }
        class ComandoAtualizarRestaurante {
            <<Command concreto desfazível>>
        }
        class ComandosSimples {
            <<Commands concretos>>
            ComandoCadastrarUsuario, ComandoRemoverUsuario
            ComandoCadastrarRestaurante, ComandoRemoverRestaurante
            ComandoAtivarRestaurante, ComandoDesativarRestaurante
        }
        class ControladorUsuario {
            <<Receiver + Strategy: Context>>
            +cadastrar(dados)
            +atualizar(id, dados)
            +listar_todos(filtro)
        }
        class ControladorRestaurante {
            <<Receiver + Observer: Subject + Strategy: Context>>
            +eventos: PublicadorEventosRestaurante
            +atualizar(id, dados)
            +ativar(id)
            +desativar(id)
            +regravar(restaurante)
            +listar_todos(filtro)
        }
        class ValidadorUsuarioBase {
            <<Composite: Component>>
            +validar(dados, repositorio, id_ignorado)*
        }
        class ValidadorUsuario {
            <<Composite: Composite>>
            +validadores: List
        }
        class ValidadoresConcretos {
            <<Composite: Leaf>>
            ValidadorLogin, ValidadorSenha, ValidadorEmail
            ValidadorPerfil, ValidadorDadosObrigatorios
            ValidadorEstudante, ValidadorGestorRestaurante
        }
        class ValidadorRestaurante
        class FabricaUsuario {
            <<Factory Method>>
            +criar(perfil, basicos, dados) Usuario
        }
        class PublicadorEventosRestaurante {
            <<Observer: Subject>>
            +inscrever(observador)
            +cancelar_inscricao(observador)
            +publicar(evento)
        }
        class ObservadorRestaurante {
            <<Observer: interface>>
            +notificar(evento)*
        }
        class NotificadorGestores {
            <<Observer concreto>>
        }
        class ObservadorLogRestaurante {
            <<Observer concreto>>
        }
        class CaixaNotificacoes {
            +adicionar(notificacao)
            +listar(usuario_id)
        }
        class EstrategiaFiltro {
            <<Strategy: interface>>
            +aceita(item)* bool
        }
        class SemFiltro {
            <<Strategy concreta>>
        }
        class FiltroUsuarioPorPerfil {
            <<Strategy concreta>>
        }
        class FiltroUsuarioPorStatus {
            <<Strategy concreta>>
        }
        class FiltroRestaurantePorStatus {
            <<Strategy concreta>>
        }
        class ServicoRelatorioAcesso {
            +gerar(formato) Documento
        }
        class TemplateRelatorioAcesso {
            <<Template Method: classe abstrata>>
            +gerar() Documento
            +formatar(estatisticas)*
        }
        class RelatorioAcessoHTML {
            <<Template Method: concreta>>
        }
        class RelatorioAcessoCSV {
            <<Template Method: concreta>>
        }
        class LoggerAplicacao {
            <<Adapter: Target>>
            +registrar(evento, detalhes, nivel)*
        }
    }

    namespace Dominio {
        class OriginadorMemento {
            <<Memento: Originator>>
            +criar_memento() MementoEntidade
            +restaurar_memento(memento)
        }
        class MementoEntidade {
            <<Memento>>
            -_estado
        }
        class UsuarioMemento {
            <<Memento>>
        }
        class RestauranteMemento {
            <<Memento>>
        }
        class Usuario {
            <<Memento: Originator>>
            +id
            +login
            +status
        }
        class Estudante
        class GestorRestaurante {
            +restaurante_id
        }
        class Administrador
        class Restaurante {
            <<State: Context + Memento: Originator>>
            -_estado: EstadoRestaurante
            +status
            +ativar()
            +desativar()
            +aceita_gestor() bool
        }
        class EstadoRestaurante {
            <<State: interface>>
            +ativar(restaurante)*
            +desativar(restaurante)*
            +aceita_gestor()* bool
        }
        class EstadoAtivo {
            <<State concreto>>
        }
        class EstadoInativo {
            <<State concreto>>
        }
        class EstadoPendente {
            <<State concreto>>
        }
        class RepositorioUsuarios {
            <<Repository: interface>>
        }
        class RepositorioRestaurantes {
            <<Repository: interface>>
        }
        class RepositorioAcessos {
            <<Repository: interface>>
        }
    }

    namespace Infraestrutura {
        class FabricaRepositorios {
            <<Abstract Factory>>
            +criar_repositorio_usuarios()*
            +criar_repositorio_restaurantes()*
            +criar_repositorio_acessos()*
        }
        class FabricaRepositoriosMemoria {
            <<Fábrica concreta>>
        }
        class FabricaRepositoriosArquivo {
            <<Fábrica concreta>>
        }
        class RepositoriosMemoria {
            <<Repository concreto>>
            RepositorioUsuariosMemoria
            RepositorioRestaurantesMemoria
            RepositorioAcessosMemoria
        }
        class RepositoriosArquivo {
            <<Repository concreto>>
            RepositorioUsuariosArquivo
            RepositorioRestaurantesArquivo
            RepositorioAcessosArquivo
        }
        class AdaptadorLogging {
            <<Adapter>>
            -logger: logging.Logger
        }
    }

    Main ..> FabricaRepositorios : escolhe
    Main ..> FacadeSingletonController : obtém
    CLI ..> FacadeSingletonController : chama

    FacadeSingletonController --> ControladorUsuario
    FacadeSingletonController --> ControladorRestaurante
    FacadeSingletonController --> ServicoRelatorioAcesso
    FacadeSingletonController --> CaixaNotificacoes
    FacadeSingletonController --> InvocadorComandos
    FacadeSingletonController ..> Comando : cria
    InvocadorComandos ..> Comando : executa
    InvocadorComandos --> ZeladorMementos
    ZeladorMementos o-- MementoEntidade : guarda
    Comando <|-- ComandoDesfazivel
    Comando <|-- ComandosSimples
    ComandoDesfazivel <|-- ComandoAtualizarUsuario
    ComandoDesfazivel <|-- ComandoAtualizarRestaurante
    ComandoAtualizarUsuario --> ControladorUsuario : receiver
    ComandoAtualizarRestaurante --> ControladorRestaurante : receiver
    ComandosSimples --> ControladorUsuario : receiver
    ComandosSimples --> ControladorRestaurante : receiver
    ComandoAtualizarUsuario ..> UsuarioMemento : restaura
    ComandoAtualizarRestaurante ..> RestauranteMemento : restaura

    ControladorUsuario --> ValidadorUsuario
    ControladorUsuario --> FabricaUsuario
    ControladorUsuario --> RepositorioUsuarios
    ControladorRestaurante --> ValidadorRestaurante
    ControladorRestaurante --> RepositorioRestaurantes
    ControladorRestaurante --> PublicadorEventosRestaurante : eventos
    ControladorUsuario ..> EstrategiaFiltro : listar_todos
    ControladorRestaurante ..> EstrategiaFiltro : listar_todos
    ControladorRestaurante ..> Restaurante : ativa/desativa

    ValidadorUsuarioBase <|-- ValidadorUsuario
    ValidadorUsuarioBase <|-- ValidadoresConcretos
    ValidadorUsuario o-- ValidadorUsuarioBase : filhos
    FabricaUsuario ..> Usuario : cria

    PublicadorEventosRestaurante o-- ObservadorRestaurante : inscritos
    ObservadorRestaurante <|-- NotificadorGestores
    ObservadorRestaurante <|-- ObservadorLogRestaurante
    NotificadorGestores --> CaixaNotificacoes
    NotificadorGestores ..> RepositorioUsuarios : gestores vinculados
    ObservadorLogRestaurante --> LoggerAplicacao

    EstrategiaFiltro <|-- SemFiltro
    EstrategiaFiltro <|-- FiltroUsuarioPorPerfil
    EstrategiaFiltro <|-- FiltroUsuarioPorStatus
    EstrategiaFiltro <|-- FiltroRestaurantePorStatus

    ServicoRelatorioAcesso ..> TemplateRelatorioAcesso : escolhe pelo formato
    ServicoRelatorioAcesso --> RepositorioAcessos
    ServicoRelatorioAcesso --> LoggerAplicacao
    TemplateRelatorioAcesso <|-- RelatorioAcessoHTML
    TemplateRelatorioAcesso <|-- RelatorioAcessoCSV
    LoggerAplicacao <|.. AdaptadorLogging

    OriginadorMemento <|-- Usuario
    OriginadorMemento <|-- Restaurante
    OriginadorMemento ..> MementoEntidade : cria
    MementoEntidade <|-- UsuarioMemento
    MementoEntidade <|-- RestauranteMemento
    Usuario <|-- Estudante
    Usuario <|-- GestorRestaurante
    Usuario <|-- Administrador
    GestorRestaurante ..> Restaurante : restaurante_id
    Restaurante --> EstadoRestaurante : estado atual
    EstadoRestaurante <|-- EstadoAtivo
    EstadoRestaurante <|-- EstadoInativo
    EstadoRestaurante <|-- EstadoPendente

    FabricaRepositorios <|-- FabricaRepositoriosMemoria
    FabricaRepositorios <|-- FabricaRepositoriosArquivo
    FabricaRepositoriosMemoria ..> RepositoriosMemoria : cria
    FabricaRepositoriosArquivo ..> RepositoriosArquivo : cria
    RepositorioUsuarios <|.. RepositoriosMemoria
    RepositorioRestaurantes <|.. RepositoriosMemoria
    RepositorioAcessos <|.. RepositoriosMemoria
    RepositoriosMemoria <|-- RepositoriosArquivo

    style FacadeSingletonController fill:#fecaca,stroke:#b91c1c,stroke-width:2px,color:#111
    style Main fill:#fff,stroke:#737373,stroke-width:2px,color:#111
    style CLI fill:#fff,stroke:#737373,stroke-width:2px,color:#111
    style Comando fill:#fde68a,stroke:#b45309,stroke-width:2px,color:#111
    style ComandoDesfazivel fill:#fde68a,stroke:#b45309,stroke-width:2px,color:#111
    style ComandosSimples fill:#fde68a,stroke:#b45309,stroke-width:2px,color:#111
    style InvocadorComandos fill:#fde68a,stroke:#b45309,stroke-width:2px,color:#111
    style ControladorUsuario fill:#bae6fd,stroke:#0369a1,stroke-width:2px,color:#111
    style ControladorRestaurante fill:#99f6e4,stroke:#0f766e,stroke-width:2px,color:#111
    style ServicoRelatorioAcesso fill:#f5d0fe,stroke:#a21caf,stroke-width:2px,color:#111
    style CaixaNotificacoes fill:#99f6e4,stroke:#0f766e,stroke-width:2px,color:#111
    style ZeladorMementos fill:#fbcfe8,stroke:#be185d,stroke-width:2px,color:#111
    style ComandoAtualizarUsuario fill:#fde68a,stroke:#b45309,stroke-width:2px,color:#111
    style ComandoAtualizarRestaurante fill:#fde68a,stroke:#b45309,stroke-width:2px,color:#111
    style OriginadorMemento fill:#fbcfe8,stroke:#be185d,stroke-width:2px,color:#111
    style MementoEntidade fill:#fbcfe8,stroke:#be185d,stroke-width:2px,color:#111
    style UsuarioMemento fill:#fbcfe8,stroke:#be185d,stroke-width:2px,color:#111
    style RestauranteMemento fill:#fbcfe8,stroke:#be185d,stroke-width:2px,color:#111
    style Usuario fill:#fbcfe8,stroke:#be185d,stroke-width:2px,color:#111
    style Estudante fill:#fed7aa,stroke:#c2410c,stroke-width:2px,color:#111
    style GestorRestaurante fill:#fed7aa,stroke:#c2410c,stroke-width:2px,color:#111
    style Administrador fill:#fed7aa,stroke:#c2410c,stroke-width:2px,color:#111
    style Restaurante fill:#bbf7d0,stroke:#15803d,stroke-width:2px,color:#111
    style EstadoRestaurante fill:#bbf7d0,stroke:#15803d,stroke-width:2px,color:#111
    style EstadoAtivo fill:#bbf7d0,stroke:#15803d,stroke-width:2px,color:#111
    style EstadoInativo fill:#bbf7d0,stroke:#15803d,stroke-width:2px,color:#111
    style EstadoPendente fill:#bbf7d0,stroke:#15803d,stroke-width:2px,color:#111
    style PublicadorEventosRestaurante fill:#99f6e4,stroke:#0f766e,stroke-width:2px,color:#111
    style ObservadorRestaurante fill:#99f6e4,stroke:#0f766e,stroke-width:2px,color:#111
    style NotificadorGestores fill:#99f6e4,stroke:#0f766e,stroke-width:2px,color:#111
    style ObservadorLogRestaurante fill:#99f6e4,stroke:#0f766e,stroke-width:2px,color:#111
    style EstrategiaFiltro fill:#bae6fd,stroke:#0369a1,stroke-width:2px,color:#111
    style SemFiltro fill:#bae6fd,stroke:#0369a1,stroke-width:2px,color:#111
    style FiltroUsuarioPorPerfil fill:#bae6fd,stroke:#0369a1,stroke-width:2px,color:#111
    style FiltroUsuarioPorStatus fill:#bae6fd,stroke:#0369a1,stroke-width:2px,color:#111
    style FiltroRestaurantePorStatus fill:#bae6fd,stroke:#0369a1,stroke-width:2px,color:#111
    style ValidadorUsuarioBase fill:#e7e5e4,stroke:#44403c,stroke-width:2px,color:#111
    style ValidadorUsuario fill:#e7e5e4,stroke:#44403c,stroke-width:2px,color:#111
    style ValidadoresConcretos fill:#e7e5e4,stroke:#44403c,stroke-width:2px,color:#111
    style ValidadorRestaurante fill:#e7e5e4,stroke:#44403c,stroke-width:2px,color:#111
    style FabricaUsuario fill:#fed7aa,stroke:#c2410c,stroke-width:2px,color:#111
    style TemplateRelatorioAcesso fill:#f5d0fe,stroke:#a21caf,stroke-width:2px,color:#111
    style RelatorioAcessoHTML fill:#f5d0fe,stroke:#a21caf,stroke-width:2px,color:#111
    style RelatorioAcessoCSV fill:#f5d0fe,stroke:#a21caf,stroke-width:2px,color:#111
    style LoggerAplicacao fill:#d9f99d,stroke:#4d7c0f,stroke-width:2px,color:#111
    style AdaptadorLogging fill:#d9f99d,stroke:#4d7c0f,stroke-width:2px,color:#111
    style RepositorioUsuarios fill:#c7d2fe,stroke:#4338ca,stroke-width:2px,color:#111
    style RepositorioRestaurantes fill:#c7d2fe,stroke:#4338ca,stroke-width:2px,color:#111
    style RepositorioAcessos fill:#c7d2fe,stroke:#4338ca,stroke-width:2px,color:#111
    style RepositoriosMemoria fill:#c7d2fe,stroke:#4338ca,stroke-width:2px,color:#111
    style RepositoriosArquivo fill:#c7d2fe,stroke:#4338ca,stroke-width:2px,color:#111
    style FabricaRepositorios fill:#ddd6fe,stroke:#6d28d9,stroke-width:2px,color:#111
    style FabricaRepositoriosMemoria fill:#ddd6fe,stroke:#6d28d9,stroke-width:2px,color:#111
    style FabricaRepositoriosArquivo fill:#ddd6fe,stroke:#6d28d9,stroke-width:2px,color:#111
```

---

## Padrões de projeto implementados

Para cada padrão: o nome, a lista de classes (com o papel de cada uma) e o objetivo de uso no projeto. Os três padrões novos da Sprint 6 são **State**, **Observer** e **Strategy**. O **Composite** já constava na tabela de padrões e foi corrigido na revisão final.

### 1. Facade 🟥
- **Classes:** `FacadeSingletonController` (fachada); por trás dela, `ControladorUsuario`, `ControladorRestaurante`, `ServicoRelatorioAcesso`, `CaixaNotificacoes` e os comandos.
- **Objetivo:** oferecer à CLI um único ponto de acesso a todas as operações de negócio (CRUD de usuários e restaurantes, desfazer, status, filtros, notificações e relatórios), escondendo como controladores, validadores, comandos e serviços são montados. Toda escrita passa pelo `InvocadorComandos` (Command). A apresentação não importa nenhum controlador (NF-MAN-02).
- **Decisão:** [ADR-0008](./07-arquitetura/adr/0008-fachada-singleton-dos-controladores.md).

### 2. Singleton 🟥
- **Classes:** `FacadeSingletonController` (`_instancia`, `_trava`, `obter_instancia`, `reiniciar`).
- **Objetivo:** garantir uma única fachada por execução, configurada uma só vez com os repositórios e o logger. O construtor direto é bloqueado, a criação é protegida por trava contra concorrência, e `copy` e `deepcopy` devolvem a mesma instância.
- **Decisão:** [ADR-0008](./07-arquitetura/adr/0008-fachada-singleton-dos-controladores.md).

### 3. Repository 🟦
- **Classes:** `RepositorioUsuarios`, `RepositorioRestaurantes` e `RepositorioAcessos` (interfaces do domínio); `RepositorioUsuariosMemoria`, `RepositorioRestaurantesMemoria`, `RepositorioAcessosMemoria`, `RepositorioUsuariosArquivo`, `RepositorioRestaurantesArquivo` e `RepositorioAcessosArquivo` (implementações).
- **Objetivo:** manter a camada de negócio dependente só de contratos de persistência, para que memória e arquivo sejam intercambiáveis sem alterar controladores (NF-MAN-01).
- **Decisão:** [ADR-0009](./07-arquitetura/adr/0009-repository-e-factory-para-entidades-persistidas.md).

### 4. Abstract Factory 🟪
- **Classes:** `FabricaRepositorios` (fábrica abstrata); `FabricaRepositoriosMemoria` e `FabricaRepositoriosArquivo` (fábricas concretas); os repositórios são os produtos.
- **Objetivo:** criar sempre uma família coerente de repositórios (todos em memória ou todos em arquivo), escolhida em um único ponto do `main.py` pela opção `--armazenamento` (RF05).
- **Decisão:** [ADR-0009](./07-arquitetura/adr/0009-repository-e-factory-para-entidades-persistidas.md).

### 5. Factory Method 🟧
- **Classes:** `FabricaUsuario` (fábrica com um método de criação por `Perfil`); produtos `Estudante`, `GestorRestaurante` e `Administrador`; cliente `ControladorUsuario`.
- **Objetivo:** tirar do controlador a decisão de qual subclasse de `Usuario` instanciar, que antes era um `if` por perfil com textos soltos.

### 6. Adapter 🟩
- **Classes:** `LoggerAplicacao` (alvo, contrato da aplicação); `AdaptadorLogging` (adaptador); `logging.Logger` (classe adaptada, da biblioteca padrão).
- **Objetivo:** registrar eventos operacionais sem acoplar a aplicação à API do módulo `logging`, convertendo `NivelEvento` nos níveis da biblioteca.
- **Decisão:** [ADR-0010](./07-arquitetura/adr/0010-adapter-para-logging.md).

### 7. Template Method 🩷
- **Classes:** `TemplateRelatorioAcesso` (classe abstrata com o método-modelo `gerar`); `RelatorioAcessoHTML` e `RelatorioAcessoCSV` (implementam `formatar`); cliente `ServicoRelatorioAcesso`.
- **Objetivo:** calcular as estatísticas de acesso uma única vez e variar só a apresentação de cada formato de relatório (RF16, RF17).
- **Decisão:** [ADR-0011](./07-arquitetura/adr/0011-template-method-para-relatorios-de-acesso.md).

### 8. Command 🟨
- **Classes:** `Comando` (interface) e `ComandoDesfazivel` (interface dos comandos que podem ser desfeitos); comandos concretos para **todas as escritas da fachada**: `ComandoCadastrarUsuario`, `ComandoAtualizarUsuario`, `ComandoRemoverUsuario`, `ComandoCadastrarRestaurante`, `ComandoAtualizarRestaurante`, `ComandoRemoverRestaurante`, `ComandoAtivarRestaurante` e `ComandoDesativarRestaurante`; `InvocadorComandos` (*Invoker*); `FacadeSingletonController` (*Client*, cria os comandos); `ControladorUsuario` e `ControladorRestaurante` (*Receivers*).
- **Objetivo:** fazer a fachada da camada de negócio trabalhar com comandos. Cada operação que altera dados vira um objeto executado por um único invocador, que, nas atualizações, captura o memento antes e o entrega ao zelador depois do sucesso. Assim só a última atualização bem-sucedida de cada entidade pode ser desfeita (RF18, RF19). Consultas e listagens não alteram estado e não viram comandos.
- **Decisão:** [ADR-0018](./07-arquitetura/adr/0018-command-em-toda-a-fachada.md), que revisa os [ADR-0012](./07-arquitetura/adr/0012-command-e-memento-para-desfazer.md) e [ADR-0013](./07-arquitetura/adr/0013-desfazer-atualizacao-de-restaurante.md).

### 9. Memento 🌸
- **Classes:** `OriginadorMemento` (base dos *Originators*); `Usuario` e `Restaurante` (*Originators*); `MementoEntidade`, `UsuarioMemento` e `RestauranteMemento` (*Mementos*); `ZeladorMementos` (*Caretaker*).
- **Objetivo:** guardar o estado anterior à última atualização sem expor os atributos internos da entidade. Como os controladores alteram as entidades no lugar, o memento guardado pelo zelador é o **único** registro do estado anterior. Os comandos não guardam o objeto nem o memento: para desfazer, buscam a entidade pelo id e recebem o memento do zelador. O memento rejeita restauração em outra classe ou em outro identificador.
- **Decisão:** [ADR-0018](./07-arquitetura/adr/0018-command-em-toda-a-fachada.md), que revisa os [ADR-0012](./07-arquitetura/adr/0012-command-e-memento-para-desfazer.md) e [ADR-0013](./07-arquitetura/adr/0013-desfazer-atualizacao-de-restaurante.md).

### 10. State 💚 — novo na Sprint 6
- **Classes:** `Restaurante` (*Context*); `EstadoRestaurante` (interface); `EstadoAtivo`, `EstadoInativo` e `EstadoPendente` (estados concretos).
- **Objetivo:** concentrar em cada status do restaurante as transições permitidas (ativar e desativar) e as regras que dependem dele, como "só restaurante ativo aceita novo gestor", em vez de `if` sobre o status espalhados pelo código (RF20).
- **Decisão:** [ADR-0014](./07-arquitetura/adr/0014-state-para-status-do-restaurante.md).

### 11. Observer 🩵 — novo na Sprint 6
- **Classes:** `PublicadorEventosRestaurante` (*Subject*, em `ControladorRestaurante.eventos`); `ObservadorRestaurante` (interface); `NotificadorGestores` e `ObservadorLogRestaurante` (observadores concretos); `EventoRestaurante` (dado publicado); `CaixaNotificacoes`.
- **Objetivo:** avisar os gestores vinculados e registrar no log cada mudança gravada em um restaurante (atualização, ativação, desativação, remoção e desfazimento), sem acoplar o controlador a quem se interessa pela mudança. Atende ao item "notificações" do documento de visão (RF21).
- **Decisão:** [ADR-0015](./07-arquitetura/adr/0015-observer-para-notificacoes-de-restaurante.md).

### 12. Strategy 💧 — novo na Sprint 6
- **Classes:** `EstrategiaFiltro` (interface); `SemFiltro`, `FiltroUsuarioPorPerfil`, `FiltroUsuarioPorStatus` e `FiltroRestaurantePorStatus` (estratégias concretas); `ControladorUsuario` e `ControladorRestaurante` (*Contexts* de `listar_todos`).
- **Objetivo:** trocar o critério de listagem sem criar um método por critério na fachada e nos controladores. Atende ao caso de uso UC07 "Filtrar Usuários por Perfil/Status", previsto desde a Sprint 1, e ao filtro de restaurantes por status (RF22, RF23).
- **Decisão:** [ADR-0016](./07-arquitetura/adr/0016-strategy-para-filtros-de-listagem.md).

### 13. Composite 🟫 — corrigido no projeto final
- **Classes:** `ValidadorUsuarioBase` (*Component*); `ValidadorUsuario` (*Composite*); `ValidadorLogin`, `ValidadorSenha`, `ValidadorEmail`, `ValidadorPerfil`, `ValidadorDadosObrigatorios`, `ValidadorEstudante` e `ValidadorGestorRestaurante` (*Leaves*).
- **Objetivo:** executar várias regras de validação como se fossem uma só, reunindo todos os motivos de recusa em uma única resposta (NF-USA-01). Na revisão final, `ValidadorUsuario` passou a herdar de `ValidadorUsuarioBase`, o que permite uma composição conter outra.
