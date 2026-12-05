"""Commands concretos de usuario que nao sao desfeitos."""

from source.aplicacao.comandos.comando import Comando
from source.aplicacao.usuarios.controlador_usuario import ControladorUsuario
from source.aplicacao.usuarios.dados_usuario import DadosUsuario
from source.dominio.usuarios.usuario import Usuario


class ComandoCadastrarUsuario(Comando):
    def __init__(self, controlador: ControladorUsuario, dados: DadosUsuario) -> None:
        self._controlador = controlador
        self._dados = dados

    def executar(self) -> Usuario:
        return self._controlador.cadastrar(self._dados)


class ComandoRemoverUsuario(Comando):
    def __init__(self, controlador: ControladorUsuario, usuario_id: int) -> None:
        self._controlador = controlador
        self.usuario_id = usuario_id

    def executar(self) -> None:
        self._controlador.remover(self.usuario_id)
