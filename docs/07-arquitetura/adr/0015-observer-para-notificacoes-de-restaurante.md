# ADR-0015: Usar Observer para notificar mudanças em restaurantes

- Status: Aceito
- Data: 2026-12-05

## Contexto

O documento de visão inclui "notificações aos estudantes sobre o status do
pedido" e a dificuldade de "informar os afetados" quando algo muda no
restaurante. Pedidos ainda não existem no sistema, mas o vínculo entre
`GestorRestaurante` e `Restaurante` existe: quando o Administrador altera ou
desativa um restaurante, o gestor vinculado precisa saber. Colocar o aviso
dentro de cada método do controlador acoplaria o controlador a todos os
interessados (notificação, log e, no futuro, estudantes com pedidos).

## Decisão

Aplicar o padrão **Observer**:

- `PublicadorEventosRestaurante` (*Subject*), em `source/aplicacao/eventos/`,
  mantém os observadores inscritos e os avisa em ordem. Cada
  `ControladorRestaurante` tem o seu, em `eventos`, e publica um
  `EventoRestaurante` depois que a mudança foi gravada: `ATUALIZADO`,
  `ATIVADO`, `DESATIVADO`, `REMOVIDO` e `ATUALIZACAO_DESFEITA`. Operações
  recusadas não publicam nada.
- `ObservadorRestaurante` é a interface dos observadores. Há dois concretos, em
  `source/aplicacao/notificacoes/`:
  - `NotificadorGestores` gera uma `Notificacao` na `CaixaNotificacoes` para
    cada gestor vinculado ao restaurante;
  - `ObservadorLogRestaurante` registra o evento pelo `LoggerAplicacao`
    (o Adapter do ADR-0010), só com o id do restaurante.
- A `FacadeSingletonController` inscreve os dois observadores ao ser criada e
  expõe `listar_notificacoes(usuario_id)`.

## Consequências

- Um novo interessado (por exemplo, estudantes com pedidos) é um novo
  observador inscrito na fachada, sem mudar o controlador.
- O controlador não conhece notificação nem log: só publica eventos.
- O publicador não recebe parâmetro novo no construtor do controlador, que
  continua com três parâmetros (CONTRIBUTING).
- As notificações ficam em memória e valem só para a execução atual; guardá-las
  em arquivo exigiria um repositório próprio e um novo ADR.
- Os observadores são chamados de forma síncrona; uma falha em um deles
  interrompe os seguintes.

## Alternativas consideradas

- Chamar a notificação e o log diretamente nos métodos do controlador:
  rejeitada pelo acoplamento e pela repetição em cada operação.
- Publicar os eventos na fachada: rejeitada porque a fachada não vê as
  operações feitas diretamente pelo controlador, como a regravação do
  desfazimento.
