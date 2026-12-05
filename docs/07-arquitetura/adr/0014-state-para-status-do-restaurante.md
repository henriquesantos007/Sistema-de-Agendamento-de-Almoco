# ADR-0014: Usar State para o status do restaurante

- Status: Aceito
- Data: 2026-12-05

## Contexto

`Restaurante` tinha o atributo `status` (`ATIVO`, `INATIVO`, `PENDENTE`) desde a
Sprint 3, mas nada no sistema o alterava nem dependia dele. Os casos de uso
previam ativar e desativar restaurantes, e a regra de negócio esperada é que um
restaurante fora de operação não receba novos gestores. Tratar isso com `if`
sobre o enum espalharia as regras de cada status pelo controlador e pelos
validadores.

## Decisão

Aplicar o padrão **State** em `source/dominio/restaurantes/estado_restaurante.py`:

- `EstadoRestaurante` é a interface dos estados, com `ativar`, `desativar` e
  `aceita_gestor`. `EstadoAtivo`, `EstadoInativo` e `EstadoPendente` são os
  estados concretos e decidem as transições permitidas; uma transição inválida
  levanta `TransicaoStatusInvalida`.
- `Restaurante` é o *Context*: guarda o estado atual em `_estado`, delega
  `ativar`, `desativar` e `aceita_gestor` a ele e expõe `status` apenas para
  leitura. O status deixa de ser atribuído diretamente.
- `ControladorRestaurante` ganha `ativar` e `desativar`, expostos pela fachada.
  `ValidadorGestorRestaurante` consulta `aceita_gestor()` para recusar um novo
  vínculo com restaurante que não está ativo; um gestor já vinculado mantém o
  vínculo na atualização.

## Consequências

- Cada regra de status fica no seu estado; um novo status é uma nova classe.
- `Restaurante.__setstate__` converte arquivos gravados antes desta decisão,
  que guardavam o enum em `status`, para o estado correspondente.
- O desfazimento de atualização (ADR-0013) restaura só os dados cadastrais e
  preserva o estado atual, porque o status muda apenas por transições.
- `EstadoPendente` ainda não é alcançado por nenhuma operação: fica reservado
  para um cadastro sujeito a aprovação e para dados já gravados com esse status.

## Alternativas consideradas

- Manter o enum e testar o status com `if` no controlador: rejeitada por
  espalhar as regras e exigir alterar vários pontos a cada status novo.
- Permitir atribuir `status` diretamente: rejeitada porque permitiria
  transições sem as regras do estado.
