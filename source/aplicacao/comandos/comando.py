from abc import ABC, abstractmethod
from typing import Any

from source.dominio.memento import MementoEntidade


class Comando(ABC):
    """Command: encapsula uma operacao da fachada como objeto."""

    @abstractmethod
    def executar(self) -> Any:
        raise NotImplementedError


class ComandoDesfazivel(Comando):
    """Command que pode ser desfeito a partir de um memento.

    O comando nao guarda o objeto-alvo nem o memento: o ``InvocadorComandos``
    pede o memento antes de executar e o entrega ao ``ZeladorMementos``;
    para desfazer, o comando recebe o memento de volta e busca a entidade
    pelo identificador.
    """

    #: Historico ao qual o comando pertence (uma entrada por chave).
    chave_historico: str

    @property
    @abstractmethod
    def alvo_id(self) -> int:
        raise NotImplementedError

    @abstractmethod
    def capturar_memento(self) -> MementoEntidade:
        raise NotImplementedError

    @abstractmethod
    def desfazer(self, memento: MementoEntidade) -> Any:
        raise NotImplementedError
