import copy
from typing import Any, Dict, Optional, Type


class MementoEntidade:
    """Memento: snapshot opaco do estado de uma entidade.

    Guarda uma copia profunda do estado, associada a classe e ao identificador
    de origem, para que nao seja restaurado em outra entidade.
    """

    def __init__(
        self,
        estado: Dict[str, Any],
        tipo_origem: Type[object],
        id_origem: Optional[int],
    ) -> None:
        self._estado = copy.deepcopy(estado)
        self._tipo_origem = tipo_origem
        self._id_origem = id_origem

    def _estado_para(
        self,
        tipo_destino: Type[object],
        id_destino: Optional[int],
    ) -> Dict[str, Any]:
        if tipo_destino is not self._tipo_origem or id_destino != self._id_origem:
            raise ValueError("O memento não pertence a esta entidade.")
        return copy.deepcopy(self._estado)


class OriginadorMemento:
    """Originator: a entidade cria e restaura o proprio snapshot.

    A subclasse define ``_classe_memento`` e precisa ter o atributo ``id``.
    """

    _classe_memento: Type[MementoEntidade] = MementoEntidade

    def criar_memento(self) -> MementoEntidade:
        return self._classe_memento(self.__dict__, type(self), self.id)

    def restaurar_memento(self, memento: MementoEntidade) -> None:
        estado_restaurado = memento._estado_para(type(self), self.id)
        self.__dict__.clear()
        self.__dict__.update(estado_restaurado)
