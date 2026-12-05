from dataclasses import dataclass
from enum import Enum


class TipoEventoRestaurante(Enum):
    ATUALIZADO = "atualizado"
    ATIVADO = "ativado"
    DESATIVADO = "desativado"
    REMOVIDO = "removido"
    ATUALIZACAO_DESFEITA = "atualizacao_desfeita"


@dataclass(frozen=True)
class EventoRestaurante:
    """Mudanca ja concluida e persistida em um restaurante."""

    tipo: TipoEventoRestaurante
    restaurante_id: int
    nome_restaurante: str
