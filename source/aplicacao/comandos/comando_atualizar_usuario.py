from source.aplicacao.comandos.comando import ComandoDesfazivel
from source.aplicacao.usuarios.controlador_usuario import ControladorUsuario
from source.aplicacao.usuarios.dados_usuario import DadosUsuario
from source.dominio.memento import MementoEntidade
from source.dominio.usuarios.usuario import Usuario

CHAVE_HISTORICO_USUARIO = "usuario"


class ComandoAtualizarUsuario(ComandoDesfazivel):
    """Command concreto da atualizacao de usuario (Receiver: ControladorUsuario)."""

    chave_historico = CHAVE_HISTORICO_USUARIO

    def __init__(
        self,
        controlador: ControladorUsuario,
        usuario_id: int,
        dados_novos: DadosUsuario,
    ) -> None:
        self._controlador = controlador
        self._usuario_id = usuario_id
        self._dados_novos = dados_novos

    @property
    def alvo_id(self) -> int:
        return self._usuario_id

    def capturar_memento(self) -> MementoEntidade:
        return self._controlador.buscar_por_id(self._usuario_id).criar_memento()

    def executar(self) -> Usuario:
        return self._controlador.atualizar(self._usuario_id, self._dados_novos)

    def desfazer(self, memento: MementoEntidade) -> Usuario:
        # O controlador atualiza o usuario no lugar: o memento e o unico
        # registro do estado anterior.
        usuario = self._controlador.buscar_por_id(self._usuario_id)
        usuario.restaurar_memento(memento)
        return self._controlador.regravar(usuario)
