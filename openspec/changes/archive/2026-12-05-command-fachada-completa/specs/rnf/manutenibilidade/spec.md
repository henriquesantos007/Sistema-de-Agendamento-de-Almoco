## MODIFIED Requirements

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
