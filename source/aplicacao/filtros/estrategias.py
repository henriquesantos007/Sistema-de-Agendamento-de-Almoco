from abc import ABC, abstractmethod
from typing import Generic, Iterable, List, Optional, TypeVar

from source.dominio.restaurantes import Restaurante, StatusRestaurante
from source.dominio.usuarios import Perfil, StatusUsuario, Usuario

T = TypeVar("T")


class EstrategiaFiltro(ABC, Generic[T]):
    """Strategy: criterio intercambiavel para selecionar itens de uma listagem."""

    @abstractmethod
    def aceita(self, item: T) -> bool:
        raise NotImplementedError


class SemFiltro(EstrategiaFiltro[object]):
    def aceita(self, item: object) -> bool:
        return True


class FiltroUsuarioPorPerfil(EstrategiaFiltro[Usuario]):
    def __init__(self, perfil: Perfil) -> None:
        self._perfil = perfil

    def aceita(self, item: Usuario) -> bool:
        return item.perfil == self._perfil.value


class FiltroUsuarioPorStatus(EstrategiaFiltro[Usuario]):
    def __init__(self, status: StatusUsuario) -> None:
        self._status = status

    def aceita(self, item: Usuario) -> bool:
        return item.status is self._status


class FiltroRestaurantePorStatus(EstrategiaFiltro[Restaurante]):
    def __init__(self, status: StatusRestaurante) -> None:
        self._status = status

    def aceita(self, item: Restaurante) -> bool:
        return item.status is self._status


def filtrar(itens: Iterable[T], estrategia: Optional[EstrategiaFiltro[T]]) -> List[T]:
    """Aplica a estrategia mantendo a ordem; sem estrategia, devolve todos."""
    criterio = estrategia or SemFiltro()
    return [item for item in itens if criterio.aceita(item)]
