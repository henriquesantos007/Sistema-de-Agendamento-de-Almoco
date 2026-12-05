from abc import ABC, abstractmethod
from typing import List

from source.aplicacao.eventos.evento_restaurante import EventoRestaurante


class ObservadorRestaurante(ABC):
    """Observer: reage as mudancas publicadas sobre restaurantes."""

    @abstractmethod
    def notificar(self, evento: EventoRestaurante) -> None:
        raise NotImplementedError


class PublicadorEventosRestaurante:
    """Subject: mantem os observadores inscritos e os avisa em ordem."""

    def __init__(self) -> None:
        self._observadores: List[ObservadorRestaurante] = []

    def inscrever(self, observador: ObservadorRestaurante) -> None:
        if observador not in self._observadores:
            self._observadores.append(observador)

    def cancelar_inscricao(self, observador: ObservadorRestaurante) -> None:
        if observador in self._observadores:
            self._observadores.remove(observador)

    def publicar(self, evento: EventoRestaurante) -> None:
        for observador in list(self._observadores):
            observador.notificar(evento)
