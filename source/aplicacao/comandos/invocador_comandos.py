from typing import Any, Optional

from source.aplicacao.comandos.comando import Comando, ComandoDesfazivel
from source.aplicacao.comandos.zelador_mementos import ZeladorMementos


class InvocadorComandos:
    """Invoker: executa qualquer comando da fachada e desfaz os desfaziveis."""

    def __init__(self, zelador: Optional[ZeladorMementos] = None) -> None:
        self._zelador = zelador or ZeladorMementos()

    def executar(self, comando: Comando) -> Any:
        if not isinstance(comando, ComandoDesfazivel):
            return comando.executar()

        # O memento e tirado antes; so vai para o zelador se a operacao
        # terminar com sucesso, para que uma recusa nao apague o historico.
        memento = comando.capturar_memento()
        resultado = comando.executar()
        self._zelador.guardar(comando, memento)
        return resultado

    def desfazer_ultimo(self, chave_historico: str) -> bool:
        """Desfaz a ultima operacao do historico; False se nao houver.

        Se o desfazimento falhar, a entrada continua no zelador para que uma
        nova tentativa seja possivel.
        """
        entrada = self._zelador.consultar(chave_historico)
        if entrada is None:
            return False
        entrada.comando.desfazer(entrada.memento)
        self._zelador.descartar(chave_historico)
        return True

    def descartar_historico(self, chave_historico: str, alvo_id: int) -> None:
        self._zelador.descartar_alvo(chave_historico, alvo_id)
