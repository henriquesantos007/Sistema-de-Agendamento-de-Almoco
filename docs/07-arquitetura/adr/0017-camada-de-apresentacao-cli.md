# ADR-0017: Separar a interface de linha de comando em uma camada de apresentação

- Status: Aceito
- Data: 2026-12-05
- Substitui: [ADR-0004](./0004-remover-pacote-de-apresentacao-vazio.md)

## Contexto

O ADR-0004 removeu o pacote `source/apresentacao/`, que estava vazio, e deixou
o `main.py` como fronteira. Desde então o `main.py` cresceu para mais de 500
linhas, misturando a composição das dependências, o roteiro de demonstração e
os menus interativos. A revisão do projeto encontrou falhas nesses menus: um
ID não numérico encerrava o programa, falhas de persistência na atualização e
na remoção não eram tratadas, Ctrl+D/Ctrl+Z gerava traceback e as opções
"Cadastrar" de usuários e o submenu de restaurantes não estavam implementados.

## Decisão

Recriar a camada de apresentação, agora com conteúdo, em `source/apresentacao/cli/`:

- `entrada.py` lê textos, senhas (sem eco), inteiros, horários e opções,
  devolvendo `None` com uma mensagem quando o valor é inválido.
- `acoes.py` executa cada operação da fachada e mostra recusas de regra de
  negócio e falhas de persistência (`Falha de persistência ao ...`, como pede a
  NF-CON-01) sem encerrar o menu.
- `menus.py`, `menu_principal.py`, `menu_usuarios.py`, `menu_restaurantes.py`
  e `relatorios.py` montam os menus; `demonstracao.py` contém o roteiro
  executado ao iniciar.
- `main.py` fica só com a composição: lê as opções, escolhe a fábrica de
  repositórios, cria o Adapter de logging, obtém a fachada e inicia a CLI.

A apresentação depende apenas da fachada e de tipos do domínio; não importa a
infraestrutura nem os controladores.

## Consequências

- Todas as operações da fachada ficam acessíveis pelo menu, inclusive as dos
  padrões do projeto final (desfazer restaurante, ativar/desativar, filtros e
  notificações).
- Entradas inválidas e fim de entrada não encerram o programa com traceback.
- A demonstração não exibe mais a senha digitada (NF-SEG-01).
- Os menus têm testes automatizados que simulam o teclado.

## Alternativas consideradas

- Manter tudo no `main.py`: rejeitada pelo tamanho do arquivo e pela mistura de
  responsabilidades.
- Criar desde já uma interface web: rejeitada por estar fora do escopo do
  projeto final.
