# manutenibilidade Specification

## Purpose
Garantir que os mecanismos de armazenamento (memória e arquivo) possam ser trocados ou acrescentados sem alterar as regras de negócio, e que os clientes acessem os controladores e o relatório de acessos por um único ponto.

## Requirements

### Requirement: NF-MAN-01 — Regras de negócio independentes do armazenamento
As camadas de domínio e de aplicação NÃO DEVEM importar módulos da camada de infraestrutura; para acessar a persistência, dependem das abstrações de repositório (`RepositorioUsuarios`, `RepositorioRestaurantes` e `RepositorioAcessos`).

**Prioridade:** Essencial
**Casos de uso:** UC05, UC06, UC12, UC14, UC22

#### Scenario: Nenhuma importação de infraestrutura
- **WHEN** se procura por importações de `source.infraestrutura` dentro de `source/dominio/` e `source/aplicacao/`
- **THEN** são encontradas 0 importações

#### Scenario: Escolha do armazenamento em um único ponto
- **WHEN** se procura onde as classes `RepositorioUsuariosMemoria`, `RepositorioUsuariosArquivo`, `RepositorioRestaurantesMemoria`, `RepositorioRestaurantesArquivo`, `RepositorioAcessosMemoria` e `RepositorioAcessosArquivo` são instanciadas no código de produção
- **THEN** todas são instanciadas em 1 único módulo: `source/infraestrutura/persistencia/fabrica_repositorios.py`

### Requirement: NF-MAN-02 — Acesso aos controladores por uma fachada única
O sistema DEVE expor as operações de usuários, de restaurantes e o relatório de acessos por uma única fachada (`FacadeSingletonController`), com exatamente 1 instância por execução, e os controladores e o serviço de relatório NÃO DEVEM ser instanciados fora dela.

**Prioridade:** Essencial
**Casos de uso:** UC05, UC06, UC12, UC13, UC14, UC15, UC16, UC17, UC22

#### Scenario: Mesma instância em todas as chamadas
- **GIVEN** a fachada foi obtida com `obter_instancia(repositorio_usuarios, repositorio_restaurantes, repositorio_acessos, logger)`
- **WHEN** `obter_instancia()` é chamado de novo, sem argumentos
- **THEN** o mesmo objeto é devolvido, e o sistema exibe "Mesma instância da fachada: True"

#### Scenario: Construtor direto bloqueado
- **WHEN** se tenta criar a fachada com `FacadeSingletonController()`
- **THEN** ocorre 1 `TypeError` com a mensagem "Use FacadeSingletonController.obter_instancia(...) em vez de instanciar diretamente."

#### Scenario: Controladores encapsulados na fachada
- **WHEN** se procura onde `ControladorUsuario`, `ControladorRestaurante` e `ServicoRelatorioAcesso` são instanciados no código de produção
- **THEN** existe exatamente 1 ponto: `source/aplicacao/fachada/facade_singleton_controller.py`
- **AND** o `main.py` importa 0 controladores

### Requirement: NF-MAN-03 — Operações de escrita executadas por Command
O sistema DEVE encapsular cada operação de escrita da fachada em um comando e executá-la por meio de `InvocadorComandos`; consultas, listagens e contagens, por não alterarem estado, DEVEM continuar sem passar pelo invocador de comandos.

**Prioridade:** Essencial
**Casos de uso:** UC05, UC08, UC12, UC15, UC16, UC21, UC23, UC24, UC25

#### Scenario: Escritas da fachada passam pelo invocador
- **WHEN** se inspecionam as operações de escrita da fachada no código de produção
- **THEN** exatamente 8 operações de cadastro, atualização, remoção, ativação ou desativação chamam `InvocadorComandos.executar`
- **AND** as 2 operações de desfazimento chamam `InvocadorComandos.desfazer_ultimo`
- **AND** 0 operações de escrita chamam diretamente um controlador

#### Scenario: Consultas permanecem delegadas diretamente
- **WHEN** se inspecionam as operações de consulta, listagem e contagem da fachada no código de produção
- **THEN** 0 delas são encapsuladas em comandos

#### Scenario: Histórico só é atualizado após sucesso
- **GIVEN** uma operação de escrita desfazível falha durante a execução
- **WHEN** o invocador processa o comando
- **THEN** o memento capturado não substitui a entrada válida existente no histórico
- **AND** uma falha ao desfazer mantém a entrada disponível para nova tentativa
