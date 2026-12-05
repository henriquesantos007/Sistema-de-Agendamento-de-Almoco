"""Commands concretos de restaurante que nao sao desfeitos."""

from source.aplicacao.comandos.comando import Comando
from source.aplicacao.restaurantes.controlador_restaurante import (
    ControladorRestaurante,
)
from source.dominio.restaurantes import DadosRestaurante, Restaurante


class ComandoCadastrarRestaurante(Comando):
    def __init__(
        self, controlador: ControladorRestaurante, dados: DadosRestaurante
    ) -> None:
        self._controlador = controlador
        self._dados = dados

    def executar(self) -> Restaurante:
        return self._controlador.cadastrar(self._dados)


class ComandoRemoverRestaurante(Comando):
    def __init__(self, controlador: ControladorRestaurante, restaurante_id: int) -> None:
        self._controlador = controlador
        self.restaurante_id = restaurante_id

    def executar(self) -> bool:
        return self._controlador.remover(self.restaurante_id)


class ComandoAtivarRestaurante(Comando):
    def __init__(self, controlador: ControladorRestaurante, restaurante_id: int) -> None:
        self._controlador = controlador
        self._restaurante_id = restaurante_id

    def executar(self) -> Restaurante:
        return self._controlador.ativar(self._restaurante_id)


class ComandoDesativarRestaurante(Comando):
    def __init__(self, controlador: ControladorRestaurante, restaurante_id: int) -> None:
        self._controlador = controlador
        self._restaurante_id = restaurante_id

    def executar(self) -> Restaurante:
        return self._controlador.desativar(self._restaurante_id)
