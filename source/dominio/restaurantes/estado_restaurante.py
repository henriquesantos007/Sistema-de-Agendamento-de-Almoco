from abc import ABC, abstractmethod
from enum import Enum
from typing import TYPE_CHECKING

from source.dominio.restaurantes.excecoes import TransicaoStatusInvalida

if TYPE_CHECKING:
    from source.dominio.restaurantes.restaurante import Restaurante


class StatusRestaurante(Enum):
    ATIVO = "ATIVO"
    INATIVO = "INATIVO"
    PENDENTE = "PENDENTE"


class EstadoRestaurante(ABC):
    """State: cada status do restaurante decide suas transicoes e regras."""

    status: StatusRestaurante

    @abstractmethod
    def ativar(self, restaurante: "Restaurante") -> None:
        raise NotImplementedError

    @abstractmethod
    def desativar(self, restaurante: "Restaurante") -> None:
        raise NotImplementedError

    @abstractmethod
    def aceita_gestor(self) -> bool:
        raise NotImplementedError


class EstadoAtivo(EstadoRestaurante):
    status = StatusRestaurante.ATIVO

    def ativar(self, restaurante: "Restaurante") -> None:
        raise TransicaoStatusInvalida("restaurante ja esta ativo")

    def desativar(self, restaurante: "Restaurante") -> None:
        restaurante._mudar_estado(EstadoInativo())

    def aceita_gestor(self) -> bool:
        return True


class EstadoInativo(EstadoRestaurante):
    status = StatusRestaurante.INATIVO

    def ativar(self, restaurante: "Restaurante") -> None:
        restaurante._mudar_estado(EstadoAtivo())

    def desativar(self, restaurante: "Restaurante") -> None:
        raise TransicaoStatusInvalida("restaurante ja esta inativo")

    def aceita_gestor(self) -> bool:
        return False


class EstadoPendente(EstadoRestaurante):
    """Reservado para cadastro sujeito a aprovacao; hoje so vem de dados gravados."""

    status = StatusRestaurante.PENDENTE

    def ativar(self, restaurante: "Restaurante") -> None:
        restaurante._mudar_estado(EstadoAtivo())

    def desativar(self, restaurante: "Restaurante") -> None:
        restaurante._mudar_estado(EstadoInativo())

    def aceita_gestor(self) -> bool:
        return False


_ESTADOS = {
    StatusRestaurante.ATIVO: EstadoAtivo,
    StatusRestaurante.INATIVO: EstadoInativo,
    StatusRestaurante.PENDENTE: EstadoPendente,
}


def estado_para(status: StatusRestaurante) -> EstadoRestaurante:
    return _ESTADOS[status]()
