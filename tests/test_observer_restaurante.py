"""Testes do padrao Observer nas mudancas de restaurante (RF21)."""

from datetime import time

import pytest

from source.aplicacao.eventos import (
    EventoRestaurante,
    ObservadorRestaurante,
    PublicadorEventosRestaurante,
    TipoEventoRestaurante,
)
from source.aplicacao.fachada import FacadeSingletonController
from source.aplicacao.notificacoes import (
    CaixaNotificacoes,
    NotificadorGestores,
    ObservadorLogRestaurante,
)
from source.aplicacao.restaurantes import (
    ControladorRestaurante,
    DadosRestauranteInvalidos,
    RestauranteVinculado,
    ValidadorRestaurante,
)
from source.aplicacao.usuarios import DadosUsuario
from source.dominio.restaurantes import DadosRestaurante, TransicaoStatusInvalida
from source.infraestrutura.persistencia.memoria import (
    RepositorioAcessosMemoria,
    RepositorioRestaurantesMemoria,
    RepositorioUsuariosMemoria,
)
from tests.apoio_relatorios import LoggerEmMemoria


class ObservadorEspiao(ObservadorRestaurante):
    def __init__(self) -> None:
        self.eventos = []

    def notificar(self, evento: EventoRestaurante) -> None:
        self.eventos.append(evento)


def dados(nome="Restaurante do CI"):
    return DadosRestaurante(
        nome=nome,
        localizacao="Centro de Informática",
        telefone="83977770000",
        horario_limite_agendamento=time(10, 30),
    )


def dados_gestor(restaurante_id, login):
    return DadosUsuario(
        perfil="gestor_restaurante", nome="Gestor", login=login,
        email=f"{login}@example.com", senha="Senha@2026",
        telefone=f"8396666{len(login):04d}", restaurante_id=restaurante_id,
    )


@pytest.fixture
def controlador_com_espiao():
    controlador = ControladorRestaurante(
        RepositorioRestaurantesMemoria(),
        ValidadorRestaurante(),
        RepositorioUsuariosMemoria(),
    )
    espiao = ObservadorEspiao()
    controlador.eventos.inscrever(espiao)
    controlador.cadastrar(dados())
    return controlador, espiao


@pytest.fixture
def fachada():
    FacadeSingletonController.reiniciar()
    logger = LoggerEmMemoria()
    fachada = FacadeSingletonController.obter_instancia(
        RepositorioUsuariosMemoria(),
        RepositorioRestaurantesMemoria(),
        RepositorioAcessosMemoria(),
        logger,
    )
    yield fachada, logger
    FacadeSingletonController.reiniciar()


def test_publicador_deve_avisar_os_inscritos_na_ordem():
    publicador = PublicadorEventosRestaurante()
    primeiro, segundo = ObservadorEspiao(), ObservadorEspiao()
    publicador.inscrever(primeiro)
    publicador.inscrever(segundo)
    evento = EventoRestaurante(TipoEventoRestaurante.ATIVADO, 1, "RU")

    publicador.publicar(evento)

    assert primeiro.eventos == [evento]
    assert segundo.eventos == [evento]


def test_publicador_nao_deve_avisar_quem_cancelou_a_inscricao():
    publicador = PublicadorEventosRestaurante()
    espiao = ObservadorEspiao()
    publicador.inscrever(espiao)
    publicador.cancelar_inscricao(espiao)

    publicador.publicar(EventoRestaurante(TipoEventoRestaurante.ATIVADO, 1, "RU"))

    assert espiao.eventos == []


def test_publicador_nao_deve_inscrever_o_mesmo_observador_duas_vezes():
    publicador = PublicadorEventosRestaurante()
    espiao = ObservadorEspiao()
    publicador.inscrever(espiao)
    publicador.inscrever(espiao)

    publicador.publicar(EventoRestaurante(TipoEventoRestaurante.ATIVADO, 1, "RU"))

    assert len(espiao.eventos) == 1


def test_controlador_deve_publicar_cada_mudanca(controlador_com_espiao):
    controlador, espiao = controlador_com_espiao
    controlador.cadastrar(dados("Sabor da Terra"))

    controlador.atualizar(1, dados("RU do CI"))
    controlador.desativar(1)
    controlador.ativar(1)
    restaurante = controlador.buscar_por_id(1)
    controlador.regravar(restaurante)
    controlador.remover(2)

    assert [(e.tipo, e.restaurante_id) for e in espiao.eventos] == [
        (TipoEventoRestaurante.ATUALIZADO, 1),
        (TipoEventoRestaurante.DESATIVADO, 1),
        (TipoEventoRestaurante.ATIVADO, 1),
        (TipoEventoRestaurante.ATUALIZACAO_DESFEITA, 1),
        (TipoEventoRestaurante.REMOVIDO, 2),
    ]
    assert espiao.eventos[-1].nome_restaurante == "Sabor da Terra"


def test_cadastro_nao_deve_publicar_evento(controlador_com_espiao):
    _, espiao = controlador_com_espiao

    assert espiao.eventos == []


def test_operacao_recusada_nao_deve_publicar_evento(controlador_com_espiao):
    controlador, espiao = controlador_com_espiao

    with pytest.raises(DadosRestauranteInvalidos):
        controlador.atualizar(1, dados(""))
    with pytest.raises(TransicaoStatusInvalida):
        controlador.ativar(1)
    assert controlador.remover(99) is False

    assert espiao.eventos == []


def test_notificador_deve_avisar_somente_os_gestores_do_restaurante():
    usuarios = RepositorioUsuariosMemoria()
    restaurantes = RepositorioRestaurantesMemoria()
    caixa = CaixaNotificacoes()
    FacadeSingletonController.reiniciar()
    try:
        fachada = FacadeSingletonController.obter_instancia(
            usuarios, restaurantes, RepositorioAcessosMemoria(), LoggerEmMemoria()
        )
        fachada.cadastrar_restaurante(dados())
        fachada.cadastrar_restaurante(dados("Sabor da Terra"))
        gestor_1 = fachada.cadastrar_usuario(dados_gestor(1, "carlos"))
        gestor_2 = fachada.cadastrar_usuario(dados_gestor(2, "dora"))
    finally:
        FacadeSingletonController.reiniciar()

    NotificadorGestores(usuarios, caixa).notificar(
        EventoRestaurante(TipoEventoRestaurante.DESATIVADO, 1, "Restaurante do CI")
    )

    assert [n.mensagem for n in caixa.listar(gestor_1.id)] == [
        "O restaurante 'Restaurante do CI' foi desativado."
    ]
    assert caixa.listar(gestor_2.id) == []


def test_observador_de_log_deve_registrar_so_o_id(fachada):
    _, logger = fachada
    ObservadorLogRestaurante(logger).notificar(
        EventoRestaurante(TipoEventoRestaurante.ATIVADO, 3, "Nome Qualquer")
    )

    evento, detalhes, _ = logger.eventos[-1]
    assert evento == "restaurante_ativado"
    assert detalhes == "restaurante_id=3"
    assert "Nome Qualquer" not in detalhes


def test_fachada_deve_notificar_o_gestor_e_registrar_no_log(fachada):
    fachada, logger = fachada
    fachada.cadastrar_restaurante(dados())
    gestor = fachada.cadastrar_usuario(dados_gestor(1, "carlos"))

    fachada.atualizar_restaurante(1, dados("RU do CI"))
    fachada.desativar_restaurante(1)
    fachada.desfazer_ultima_atualizacao_restaurante()

    assert [n.mensagem for n in fachada.listar_notificacoes(gestor.id)] == [
        "Os dados do restaurante 'RU do CI' foram atualizados.",
        "O restaurante 'RU do CI' foi desativado.",
        "A última atualização do restaurante 'Restaurante do CI' foi desfeita.",
    ]
    eventos_log = [e for e, _, _ in logger.eventos if e.startswith("restaurante_")]
    assert eventos_log == [
        "restaurante_atualizado",
        "restaurante_desativado",
        "restaurante_atualizacao_desfeita",
    ]


def test_remocao_recusada_por_gestor_nao_deve_notificar(fachada):
    fachada, logger = fachada
    fachada.cadastrar_restaurante(dados())
    gestor = fachada.cadastrar_usuario(dados_gestor(1, "carlos"))

    with pytest.raises(RestauranteVinculado):
        fachada.remover_restaurante(1)

    assert fachada.listar_notificacoes(gestor.id) == []
    assert [
        evento for evento, _, _ in logger.eventos
        if evento == "restaurante_removido"
    ] == []


def test_remocao_bem_sucedida_registra_evento_sem_notificar_gestores(fachada):
    fachada, logger = fachada
    fachada.cadastrar_restaurante(dados())
    fachada.cadastrar_restaurante(dados("Sabor da Terra"))
    gestor = fachada.cadastrar_usuario(dados_gestor(2, "dora"))

    assert fachada.remover_restaurante(1) is True

    eventos_remocao = [
        (evento, detalhes)
        for evento, detalhes, _ in logger.eventos
        if evento == "restaurante_removido"
    ]
    assert eventos_remocao == [("restaurante_removido", "restaurante_id=1")]
    assert fachada.listar_notificacoes(gestor.id) == []


def test_usuario_sem_notificacoes_deve_receber_lista_vazia(fachada):
    fachada, _ = fachada

    assert fachada.listar_notificacoes(42) == []
