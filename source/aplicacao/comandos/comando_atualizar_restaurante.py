from typing import Optional

from source.aplicacao.comandos.comando import Comando
from source.aplicacao.restaurantes.controlador_restaurante import (
    ControladorRestaurante,
)
from source.dominio.restaurantes import (
    DadosRestaurante,
    Restaurante,
    RestauranteMemento,
)


class ComandoAtualizarRestaurante(Comando):
    """Command concreto da atualizacao de restaurante.

    Captura o memento do restaurante antes de delegar a atualizacao ao
    ``ControladorRestaurante`` (Receiver) e o guarda para o desfazimento
    (Caretaker).
    """

    def __init__(
        self,
        controlador: ControladorRestaurante,
        restaurante_id: int,
        dados_novos: DadosRestaurante,
    ) -> None:
        self._controlador = controlador
        self._restaurante_id = restaurante_id
        self._dados_novos = dados_novos
        self._memento: Optional[RestauranteMemento] = None
        self._restaurante_alvo: Optional[Restaurante] = None

    @property
    def restaurante_id(self) -> int:
        return self._restaurante_id

    def executar(self) -> Restaurante:
        self._restaurante_alvo = self._controlador.buscar_por_id(
            self._restaurante_id
        )
        self._memento = self._restaurante_alvo.criar_memento()
        return self._controlador.atualizar(self._restaurante_id, self._dados_novos)

    def desfazer(self) -> Restaurante:
        if self._memento is None or self._restaurante_alvo is None:
            raise ValueError("Não há estado anterior capturado para restaurar.")

        self._restaurante_alvo.restaurar_memento(self._memento)
        return self._controlador.regravar(self._restaurante_alvo)
