# ADR-0018: Passar todas as escritas da fachada por Command, com Invoker e Caretaker próprios

- Status: Aceito
- Data: 2026-12-05
- Substitui em parte: [ADR-0012](./0012-command-e-memento-para-desfazer.md) e [ADR-0013](./0013-desfazer-atualizacao-de-restaurante.md)

## Contexto

O enunciado da Sprint 5 pede para "alterar a fachada da camada de negócio para
utilizar o padrão Command". Os ADRs 0012 e 0013 aplicaram o Command somente às
atualizações de usuário e de restaurante; cadastrar, remover, ativar e
desativar continuavam chamando os controladores diretamente. Uma revisão do
projeto apontou ainda que:

- o `ControladorUsuario.atualizar` gravava uma cópia profunda do usuário, de
  modo que o objeto guardado pelo comando nunca mudava e o Memento não fazia
  trabalho real;
- cada comando guardava o objeto-alvo além do memento;
- a fachada e os comandos acumulavam os papéis de *Invoker* e *Caretaker*.

## Decisão

- **Command em toda a escrita.** `Comando` declara só `executar`;
  `ComandoDesfazivel` acrescenta `capturar_memento` e `desfazer(memento)`.
  Todas as operações de escrita da fachada viram comandos:
  `ComandoCadastrarUsuario`, `ComandoAtualizarUsuario`, `ComandoRemoverUsuario`,
  `ComandoCadastrarRestaurante`, `ComandoAtualizarRestaurante`,
  `ComandoRemoverRestaurante`, `ComandoAtivarRestaurante` e
  `ComandoDesativarRestaurante`. Consultas, listagens e contagens não mudam
  estado e continuam delegadas diretamente.
- **Invoker próprio.** `InvocadorComandos` executa qualquer comando. Para um
  comando desfazível, pede o memento antes de executar e só o entrega ao
  zelador se a operação terminar com sucesso; `desfazer_ultimo(chave)` devolve
  o memento ao comando e só descarta a entrada se o desfazimento der certo.
- **Caretaker próprio.** `ZeladorMementos` guarda o comando e o memento da
  última operação de cada histórico (`usuario` e `restaurante`), sem ler o
  conteúdo do memento. A remoção de uma entidade descarta a entrada dela.
- **Comando sem estado da entidade.** Os comandos guardam só o controlador, o
  id e os dados. Para desfazer, buscam a entidade pelo id e a restauram com o
  memento recebido.
- **Memento necessário.** `ControladorUsuario.atualizar` passa a alterar o
  usuário no lugar, como o de restaurantes já fazia. Nenhuma cópia do estado
  anterior fica no repositório: o memento é o único caminho de volta. Se a
  gravação em arquivo falhar, `RepositorioUsuariosArquivo` recarrega o estado
  gravado, como o repositório de restaurantes.

## Consequências

- A fachada vira cliente do Command: cria o comando e o entrega ao invocador.
- Os papéis ficam separados: `Usuario` e `Restaurante` são *Originators*,
  `UsuarioMemento` e `RestauranteMemento` são *Mementos*, `ZeladorMementos` é o
  *Caretaker*, `InvocadorComandos` é o *Invoker*, os comandos concretos são os
  *Commands* e os controladores são os *Receivers*.
- O comportamento visível de RF18 e RF19 não muda; os testes existentes
  continuam passando sem alteração, exceto o teste unitário do comando, que
  seguia a assinatura antiga.
- Um novo histórico desfazível é só um novo `ComandoDesfazivel` com outra
  `chave_historico`.

## Alternativas consideradas

- Manter o Command só nas atualizações e justificar no ADR: rejeitada porque o
  enunciado pede a fachada baseada em Command.
- Tornar cadastrar e remover desfazíveis: rejeitada por estar fora do que o
  enunciado pede ("desfazer apenas a última atualização") e porque desfazer uma
  remoção recriaria entidades com vínculos que podem já não existir.
