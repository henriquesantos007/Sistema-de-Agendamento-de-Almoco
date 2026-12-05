# Arquitetura

Esta documentação descreve a implementação atual do repositório, um monólito
modular executado pela linha de comando. A visão de produto prevê uma aplicação
web, mas essa interface ainda não está implementada; os wireframes em
[06-interface](../06-interface/README.md) são conceituais.

- [Arquitetura lógica](./arquitetura-logica.md): camadas, responsabilidades e
  dependências.
- [Arquitetura física](./arquitetura-fisica.md): processo, ambiente de execução
  e persistência.
- [Atendimento dos RNFs](./atendimento-rnfs.md): relação de cada requisito não
  funcional com mecanismos e critérios de verificação.
- [ADR-0008 — Fachada Singleton](./adr/0008-fachada-singleton-dos-controladores.md):
  decisão de centralizar os controladores na fachada única.
- [ADR-0009 — Repository e Factory](./adr/0009-repository-e-factory-para-entidades-persistidas.md):
  decisão de usar contratos de repositório para usuários, restaurantes e
  registros de acesso, criados pelo Abstract Factory `FabricaRepositorios`.
- [ADR-0010 — Adapter para logging](./adr/0010-adapter-para-logging.md):
  decisão de isolar a biblioteca `logging` atrás de um Adapter.
- [ADR-0011 — Template Method para relatórios de acesso](./adr/0011-template-method-para-relatorios-de-acesso.md):
  decisão de compartilhar o fluxo de geração dos relatórios HTML e CSV.
- [ADR-0012 — Command e Memento para desfazer atualização](./adr/0012-command-e-memento-para-desfazer.md):
  decisão de encapsular a atualização de usuário e preservar seu estado
  anterior para permitir reverter a última alteração.
- [ADR-0013 — Desfazer atualização de restaurante](./adr/0013-desfazer-atualizacao-de-restaurante.md):
  extensão de Command e Memento para a nova entidade, com o Memento extraído
  para uma base comum do domínio.
- [ADR-0014 — State para o status do restaurante](./adr/0014-state-para-status-do-restaurante.md):
  ativação e desativação com as regras de cada status em classes de estado.
- [ADR-0015 — Observer para notificações](./adr/0015-observer-para-notificacoes-de-restaurante.md):
  eventos publicados pelo controlador de restaurantes e observadores de
  notificação e de log.
- [ADR-0016 — Strategy para filtros de listagem](./adr/0016-strategy-para-filtros-de-listagem.md):
  critérios intercambiáveis para listar usuários e restaurantes.
- [ADR-0017 — Camada de apresentação CLI](./adr/0017-camada-de-apresentacao-cli.md):
  menus e demonstração separados da composição do `main.py`.
- [ADR-0018 — Command em toda a fachada](./adr/0018-command-em-toda-a-fachada.md):
  todas as escritas como comandos, com `InvocadorComandos` (Invoker) e
  `ZeladorMementos` (Caretaker) próprios.

O diagrama de classes de projeto e os padrões estão em
[08-projeto.md](../08-projeto.md). O modelo C4 final, com uma cor por padrão e
o diagrama de classes final, está em
[09-projeto-final-c4.md](../09-projeto-final-c4.md).
