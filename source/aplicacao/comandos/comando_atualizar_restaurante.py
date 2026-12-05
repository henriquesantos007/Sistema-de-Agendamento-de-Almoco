from source.aplicacao.comandos.comando import ComandoDesfazivel
from source.aplicacao.restaurantes.controlador_restaurante import (
    ControladorRestaurante,
)
from source.dominio.memento import MementoEntidade
from source.dominio.restaurantes import DadosRestaurante, Restaurante

CHAVE_HISTORICO_RESTAURANTE = "restaurante"


class ComandoAtualizarRestaurante(ComandoDesfazivel):
    """Command concreto da atualizacao de restaurante (Receiver: ControladorRestaurante)."""

    chave_historico = CHAVE_HISTORICO_RESTAURANTE

    def __init__(
        self,
        controlador: ControladorRestaurante,
        restaurante_id: int,
        dados_novos: DadosRestaurante,
    ) -> None:
        self._controlador = controlador
        self._restaurante_id = restaurante_id
        self._dados_novos = dados_novos

    @property
    def alvo_id(self) -> int:
        return self._restaurante_id

    def capturar_memento(self) -> MementoEntidade:
        return self._controlador.buscar_por_id(self._restaurante_id).criar_memento()

    def executar(self) -> Restaurante:
        return self._controlador.atualizar(self._restaurante_id, self._dados_novos)

    def desfazer(self, memento: MementoEntidade) -> Restaurante:
        restaurante = self._controlador.buscar_por_id(self._restaurante_id)
        restaurante.restaurar_memento(memento)
        return self._controlador.regravar(restaurante)
