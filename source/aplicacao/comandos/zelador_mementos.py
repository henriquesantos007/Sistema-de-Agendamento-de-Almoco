from dataclasses import dataclass
from typing import Dict, Optional

from source.aplicacao.comandos.comando import ComandoDesfazivel
from source.dominio.memento import MementoEntidade


@dataclass(frozen=True)
class EntradaHistorico:
    comando: ComandoDesfazivel
    memento: MementoEntidade


class ZeladorMementos:
    """Caretaker: guarda os mementos sem nunca ler o conteudo deles.

    Mantem somente a ultima entrada de cada historico (por exemplo, a ultima
    atualizacao de usuario e a ultima de restaurante).
    """

    def __init__(self) -> None:
        self._entradas: Dict[str, EntradaHistorico] = {}

    def guardar(
        self, comando: ComandoDesfazivel, memento: MementoEntidade
    ) -> None:
        self._entradas[comando.chave_historico] = EntradaHistorico(comando, memento)

    def consultar(self, chave: str) -> Optional[EntradaHistorico]:
        return self._entradas.get(chave)

    def descartar(self, chave: str) -> None:
        self._entradas.pop(chave, None)

    def descartar_alvo(self, chave: str, alvo_id: int) -> None:
        """Descarta a entrada se ela se refere a entidade informada."""
        entrada = self._entradas.get(chave)
        if entrada is not None and entrada.comando.alvo_id == alvo_id:
            self.descartar(chave)
