from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List


@dataclass(frozen=True)
class Notificacao:
    usuario_id: int
    mensagem: str
    data_hora: datetime = field(default_factory=datetime.now)


class CaixaNotificacoes:
    """Guarda, durante a execucao, as notificacoes de cada usuario."""

    def __init__(self) -> None:
        self._por_usuario: Dict[int, List[Notificacao]] = {}

    def adicionar(self, notificacao: Notificacao) -> None:
        self._por_usuario.setdefault(notificacao.usuario_id, []).append(notificacao)

    def listar(self, usuario_id: int) -> List[Notificacao]:
        return list(self._por_usuario.get(usuario_id, []))
