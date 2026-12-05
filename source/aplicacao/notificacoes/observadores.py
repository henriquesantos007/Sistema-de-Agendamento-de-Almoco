from source.aplicacao.eventos import (
    EventoRestaurante,
    ObservadorRestaurante,
    TipoEventoRestaurante,
)
from source.aplicacao.logger_aplicacao import LoggerAplicacao
from source.aplicacao.notificacoes.caixa_notificacoes import (
    CaixaNotificacoes,
    Notificacao,
)
from source.dominio.usuarios import GestorRestaurante, RepositorioUsuarios

MENSAGENS = {
    TipoEventoRestaurante.ATUALIZADO: "Os dados do restaurante '{nome}' foram atualizados.",
    TipoEventoRestaurante.ATIVADO: "O restaurante '{nome}' foi ativado.",
    TipoEventoRestaurante.DESATIVADO: "O restaurante '{nome}' foi desativado.",
    TipoEventoRestaurante.REMOVIDO: "O restaurante '{nome}' foi removido.",
    TipoEventoRestaurante.ATUALIZACAO_DESFEITA: (
        "A última atualização do restaurante '{nome}' foi desfeita."
    ),
}

PREFIXO_EVENTO_LOG = "restaurante_"


class NotificadorGestores(ObservadorRestaurante):
    """Avisa os gestores vinculados ao restaurante que mudou."""

    def __init__(
        self,
        repositorio_usuarios: RepositorioUsuarios,
        caixa: CaixaNotificacoes,
    ) -> None:
        self._repositorio_usuarios = repositorio_usuarios
        self._caixa = caixa

    def notificar(self, evento: EventoRestaurante) -> None:
        mensagem = MENSAGENS[evento.tipo].format(nome=evento.nome_restaurante)
        for usuario in self._repositorio_usuarios.listar_todos():
            if (
                isinstance(usuario, GestorRestaurante)
                and usuario.restaurante_id == evento.restaurante_id
            ):
                self._caixa.adicionar(Notificacao(usuario.id, mensagem))


class ObservadorLogRestaurante(ObservadorRestaurante):
    """Registra cada mudanca de restaurante no log, sem dados pessoais."""

    def __init__(self, logger: LoggerAplicacao) -> None:
        self._logger = logger

    def notificar(self, evento: EventoRestaurante) -> None:
        self._logger.registrar(
            PREFIXO_EVENTO_LOG + evento.tipo.value,
            f"restaurante_id={evento.restaurante_id}",
        )
