# Design: Command em todas as escritas da fachada

## Contexto

A `FacadeSingletonController` já usava comandos para desfazer atualizações,
mas ainda executava diretamente outras operações que alteram estado. Isso
deixava a fachada com mais de um caminho para escrita e não atendia ao uso
consistente de Command previsto para a Sprint 5.

## Decisões

- Encapsular as oito operações de cadastro, atualização, remoção, ativação e
  desativação em comandos concretos.
- Fazer a fachada criar os comandos e entregá-los ao `InvocadorComandos`;
  consultas, listagens e contagens continuam delegadas diretamente.
- Manter o desfazimento apenas para atualizações. O invocador captura o
  Memento antes de executar a atualização e registra-o no zelador somente
  após sucesso.
- Manter no `ZeladorMementos` apenas a última entrada de cada histórico,
  sem inspecionar o conteúdo dos Mementos. Uma remoção descarta o histórico
  da entidade removida.
- Fazer os comandos desfazíveis guardarem o controlador, o identificador e
  os dados necessários, e buscar a entidade pelo identificador ao desfazer.

## Consequências

- As dez operações de escrita da fachada (oito execuções de comandos e dois
  desfazimentos) passam por uma única abstração de invocação.
- A fachada deixa de executar diretamente mutações nos controladores.
- O comportamento funcional de cadastro, atualização, remoção, ativação,
  desativação e desfazimento permanece inalterado.
- A [ADR-0018](../../../../docs/07-arquitetura/adr/0018-command-em-toda-a-fachada.md)
  registra a decisão arquitetural completa.
