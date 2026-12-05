# Command em todas as escritas da fachada

## Por quê

A Sprint 5 pede que a fachada da camada de negócio utilize o padrão Command.
O código havia aplicado esse padrão somente às atualizações de usuário e de
restaurante; as demais operações de escrita ainda eram delegadas diretamente
aos controladores.

## O que muda

- Encapsula cadastro, atualização, remoção, ativação e desativação em comandos.
- Centraliza execução e desfazimento no `InvocadorComandos`.
- Separa o armazenamento do histórico de Mementos no `ZeladorMementos`.
- Atualiza a especificação de manutenibilidade para refletir o comportamento
  entregue.

## Fora de escopo

- Tornar cadastro, remoção, ativação ou desativação desfazíveis.
- Alterar o comportamento visível das operações da fachada.
- Manter o histórico de desfazimento após o encerramento do processo.
- Adicionar novas operações ou interfaces ao sistema.
