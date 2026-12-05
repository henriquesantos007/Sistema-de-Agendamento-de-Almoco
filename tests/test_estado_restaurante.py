"""Testes do padrao State no status do restaurante (RF20)."""

import pickle
from datetime import time

import pytest

from source.aplicacao.fachada import FacadeSingletonController
from source.aplicacao.restaurantes import RestauranteNaoEncontrado
from source.aplicacao.usuarios import DadosUsuario, DadosUsuarioInvalidos
from source.dominio.restaurantes import (
    DadosRestaurante,
    EstadoAtivo,
    EstadoInativo,
    EstadoPendente,
    Restaurante,
    StatusRestaurante,
    TransicaoStatusInvalida,
)
from source.infraestrutura.persistencia.arquivo import (
    RepositorioRestaurantesArquivo,
)
from source.infraestrutura.persistencia.memoria import (
    RepositorioAcessosMemoria,
    RepositorioRestaurantesMemoria,
    RepositorioUsuariosMemoria,
)
from tests.apoio_relatorios import LoggerEmMemoria


def dados(nome="Restaurante do CI"):
    return DadosRestaurante(
        nome=nome,
        localizacao="Centro de Informática",
        telefone="83977770000",
        horario_limite_agendamento=time(10, 30),
    )


def dados_gestor(restaurante_id, login="carlossouza", telefone="83966660000"):
    return DadosUsuario(
        perfil="gestor_restaurante",
        nome="Carlos Souza",
        login=login,
        email=f"{login}@example.com",
        senha="Senha@2026",
        telefone=telefone,
        restaurante_id=restaurante_id,
    )


def criar_fachada(repositorio_restaurantes):
    FacadeSingletonController.reiniciar()
    return FacadeSingletonController.obter_instancia(
        RepositorioUsuariosMemoria(),
        repositorio_restaurantes,
        RepositorioAcessosMemoria(),
        LoggerEmMemoria(),
    )


@pytest.fixture
def fachada():
    yield criar_fachada(RepositorioRestaurantesMemoria())
    FacadeSingletonController.reiniciar()


def test_restaurante_novo_deve_comecar_ativo_e_aceitar_gestor():
    restaurante = Restaurante(dados())

    assert restaurante.status is StatusRestaurante.ATIVO
    assert restaurante.aceita_gestor() is True


def test_desativar_e_ativar_devem_trocar_o_estado():
    restaurante = Restaurante(dados())

    restaurante.desativar()
    assert restaurante.status is StatusRestaurante.INATIVO
    assert restaurante.aceita_gestor() is False

    restaurante.ativar()
    assert restaurante.status is StatusRestaurante.ATIVO


def test_nao_deve_ativar_restaurante_ja_ativo():
    with pytest.raises(TransicaoStatusInvalida, match="restaurante ja esta ativo"):
        Restaurante(dados()).ativar()


def test_nao_deve_desativar_restaurante_ja_inativo():
    restaurante = Restaurante(dados())
    restaurante.desativar()

    with pytest.raises(TransicaoStatusInvalida, match="restaurante ja esta inativo"):
        restaurante.desativar()


@pytest.mark.parametrize(
    "transicao, status_final",
    [("ativar", StatusRestaurante.ATIVO), ("desativar", StatusRestaurante.INATIVO)],
)
def test_pendente_deve_poder_ser_ativado_ou_desativado(transicao, status_final):
    restaurante = Restaurante(dados())
    restaurante._mudar_estado(EstadoPendente())
    assert restaurante.aceita_gestor() is False

    getattr(restaurante, transicao)()

    assert restaurante.status is status_final


def test_cada_estado_deve_informar_seu_status():
    assert EstadoAtivo().status is StatusRestaurante.ATIVO
    assert EstadoInativo().status is StatusRestaurante.INATIVO
    assert EstadoPendente().status is StatusRestaurante.PENDENTE


def test_restaurante_gravado_antes_do_state_deve_ser_lido_com_o_status():
    restaurante = Restaurante(dados())
    estado_antigo = dict(restaurante.__dict__)
    del estado_antigo["_estado"]
    estado_antigo["status"] = StatusRestaurante.INATIVO

    antigo = Restaurante.__new__(Restaurante)
    antigo.__setstate__(estado_antigo)

    assert antigo.status is StatusRestaurante.INATIVO
    assert antigo.aceita_gestor() is False
    assert "status" not in antigo.__dict__


def test_fachada_deve_desativar_e_ativar_restaurante(fachada):
    fachada.cadastrar_restaurante(dados())

    assert fachada.desativar_restaurante(1).status is StatusRestaurante.INATIVO
    assert fachada.buscar_restaurante(1).status is StatusRestaurante.INATIVO
    assert fachada.ativar_restaurante(1).status is StatusRestaurante.ATIVO


def test_fachada_deve_recusar_transicao_invalida(fachada):
    fachada.cadastrar_restaurante(dados())

    with pytest.raises(TransicaoStatusInvalida):
        fachada.ativar_restaurante(1)


def test_fachada_deve_recusar_restaurante_inexistente(fachada):
    with pytest.raises(RestauranteNaoEncontrado):
        fachada.desativar_restaurante(99)


def test_restaurante_inativo_nao_deve_aceitar_novo_gestor(fachada):
    fachada.cadastrar_restaurante(dados())
    fachada.desativar_restaurante(1)

    with pytest.raises(DadosUsuarioInvalidos) as erro:
        fachada.cadastrar_usuario(dados_gestor(1))

    assert erro.value.erros == ["restaurante inativo nao aceita gestor"]


def test_gestor_ja_vinculado_deve_poder_ser_atualizado_com_restaurante_inativo(fachada):
    fachada.cadastrar_restaurante(dados())
    gestor = fachada.cadastrar_usuario(dados_gestor(1))
    fachada.desativar_restaurante(1)

    atualizado = fachada.atualizar_usuario(
        gestor.id, dados_gestor(1, telefone="83955550000")
    )

    assert atualizado.telefone == "83955550000"


def test_desfazer_atualizacao_nao_deve_reverter_o_status(fachada):
    fachada.cadastrar_restaurante(dados())
    fachada.atualizar_restaurante(1, dados(nome="RU do CI"))
    fachada.desativar_restaurante(1)

    fachada.desfazer_ultima_atualizacao_restaurante()

    restaurante = fachada.buscar_restaurante(1)
    assert restaurante.nome == "Restaurante do CI"
    assert restaurante.status is StatusRestaurante.INATIVO


def test_status_deve_ser_persistido_no_arquivo(tmp_path):
    caminho = tmp_path / "restaurantes.bin"
    fachada = criar_fachada(RepositorioRestaurantesArquivo(caminho))
    try:
        fachada.cadastrar_restaurante(dados())
        fachada.desativar_restaurante(1)
    finally:
        FacadeSingletonController.reiniciar()

    recarregado = RepositorioRestaurantesArquivo(caminho).buscar_por_id(1)
    assert recarregado.status is StatusRestaurante.INATIVO


def test_restaurante_deve_sobreviver_a_pickle_com_o_estado():
    restaurante = Restaurante(dados())
    restaurante.desativar()

    copia = pickle.loads(pickle.dumps(restaurante))

    assert copia.status is StatusRestaurante.INATIVO
