"""Testes do Command + Memento na atualizacao de restaurante (RF19)."""

from datetime import time

import pytest

from source.aplicacao.fachada import FacadeSingletonController
from source.aplicacao.restaurantes import (
    DadosRestauranteInvalidos,
    RestauranteNaoEncontrado,
)
from source.aplicacao.usuarios import DadosUsuario
from source.dominio.restaurantes import (
    DadosRestaurante,
    ErroPersistencia,
    Restaurante,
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


def dados(nome="Restaurante do CI", horario=time(10, 30)):
    return DadosRestaurante(
        nome=nome,
        localizacao="Centro de Informática",
        telefone="83977770000",
        horario_limite_agendamento=horario,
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


@pytest.fixture
def fachada_com_arquivo(tmp_path):
    caminho = tmp_path / "restaurantes.bin"
    yield criar_fachada(RepositorioRestaurantesArquivo(caminho)), caminho
    FacadeSingletonController.reiniciar()


def test_memento_deve_restaurar_o_estado_do_restaurante():
    restaurante = Restaurante(dados())
    restaurante.id = 1
    memento = restaurante.criar_memento()

    restaurante.atualizar_dados(dados(nome="RU do CI", horario=time(11, 0)))
    restaurante.restaurar_memento(memento)

    assert restaurante.nome == "Restaurante do CI"
    assert restaurante.horario_limite_agendamento == time(10, 30)


def test_memento_nao_deve_ser_restaurado_em_outro_restaurante():
    origem = Restaurante(dados())
    origem.id = 1
    destino = Restaurante(dados())
    destino.id = 2

    with pytest.raises(ValueError, match="não pertence"):
        destino.restaurar_memento(origem.criar_memento())


def test_deve_desfazer_a_ultima_atualizacao_de_restaurante(fachada):
    restaurante = fachada.cadastrar_restaurante(dados())
    data_cadastro = restaurante.data_cadastro
    fachada.atualizar_restaurante(1, dados(nome="RU do CI", horario=time(11, 0)))

    assert fachada.desfazer_ultima_atualizacao_restaurante() is True

    restaurado = fachada.buscar_restaurante(1)
    assert restaurado.nome == "Restaurante do CI"
    assert restaurado.horario_limite_agendamento == time(10, 30)
    assert restaurado.id == 1
    assert restaurado.data_cadastro == data_cadastro


def test_deve_informar_quando_nao_ha_atualizacao_para_desfazer(fachada):
    fachada.cadastrar_restaurante(dados())

    assert fachada.desfazer_ultima_atualizacao_restaurante() is False
    assert fachada.buscar_restaurante(1).nome == "Restaurante do CI"


def test_deve_desfazer_somente_a_atualizacao_mais_recente(fachada):
    fachada.cadastrar_restaurante(dados())
    fachada.atualizar_restaurante(1, dados(nome="Primeira"))
    fachada.atualizar_restaurante(1, dados(nome="Segunda"))

    assert fachada.desfazer_ultima_atualizacao_restaurante() is True
    assert fachada.buscar_restaurante(1).nome == "Primeira"
    assert fachada.desfazer_ultima_atualizacao_restaurante() is False
    assert fachada.buscar_restaurante(1).nome == "Primeira"


def test_atualizacao_invalida_nao_deve_descartar_o_historico_valido(fachada):
    fachada.cadastrar_restaurante(dados())
    fachada.atualizar_restaurante(1, dados(nome="RU do CI"))

    with pytest.raises(DadosRestauranteInvalidos):
        fachada.atualizar_restaurante(1, dados(nome=""))

    assert fachada.desfazer_ultima_atualizacao_restaurante() is True
    assert fachada.buscar_restaurante(1).nome == "Restaurante do CI"


def test_atualizacao_de_restaurante_inexistente_nao_deve_gerar_historico(fachada):
    with pytest.raises(RestauranteNaoEncontrado):
        fachada.atualizar_restaurante(99, dados())

    assert fachada.desfazer_ultima_atualizacao_restaurante() is False


def test_remocao_deve_descartar_o_desfazimento_do_mesmo_restaurante(fachada):
    fachada.cadastrar_restaurante(dados())
    fachada.atualizar_restaurante(1, dados(nome="RU do CI"))

    assert fachada.remover_restaurante(1) is True
    assert fachada.desfazer_ultima_atualizacao_restaurante() is False


def test_remocao_de_outro_restaurante_deve_manter_o_desfazimento(fachada):
    fachada.cadastrar_restaurante(dados())
    fachada.cadastrar_restaurante(dados(nome="Sabor da Terra"))
    fachada.atualizar_restaurante(1, dados(nome="RU do CI"))

    fachada.remover_restaurante(2)

    assert fachada.desfazer_ultima_atualizacao_restaurante() is True
    assert fachada.buscar_restaurante(1).nome == "Restaurante do CI"


def test_desfazer_restaurante_nao_deve_afetar_o_desfazer_de_usuario(fachada):
    fachada.cadastrar_restaurante(dados())
    usuario = fachada.cadastrar_usuario(DadosUsuario(
        perfil="administrador", nome="Ana", login="ana",
        email="ana@example.com", senha="Senha@2026", telefone="83999990000",
    ))
    fachada.atualizar_usuario(usuario.id, DadosUsuario(
        perfil="administrador", nome="Ana Maria", login="ana",
        email="ana@example.com", senha=usuario.senha, telefone="83999990000",
    ))
    fachada.atualizar_restaurante(1, dados(nome="RU do CI"))

    assert fachada.desfazer_ultima_atualizacao_restaurante() is True
    assert fachada.buscar_usuario(usuario.id).nome == "Ana Maria"
    assert fachada.desfazer_ultima_atualizacao_usuario() is True
    assert fachada.buscar_usuario(usuario.id).nome == "Ana"


def test_desfazimento_deve_persistir_no_arquivo(fachada_com_arquivo):
    fachada, caminho = fachada_com_arquivo
    fachada.cadastrar_restaurante(dados())
    fachada.atualizar_restaurante(1, dados(nome="RU do CI"))

    fachada.desfazer_ultima_atualizacao_restaurante()

    recarregado = RepositorioRestaurantesArquivo(caminho).buscar_por_id(1)
    assert recarregado.nome == "Restaurante do CI"


def test_falha_ao_persistir_desfazimento_deve_manter_o_comando(
    fachada_com_arquivo, monkeypatch
):
    fachada, caminho = fachada_com_arquivo
    fachada.cadastrar_restaurante(dados())
    fachada.atualizar_restaurante(1, dados(nome="RU do CI"))
    repositorio = fachada._repositorio_restaurantes
    salvar_original = repositorio._salvar
    falhas = iter([True])

    def salvar_que_falha_uma_vez():
        if next(falhas, False):
            raise ErroPersistencia("disco cheio")
        salvar_original()

    monkeypatch.setattr(repositorio, "_salvar", salvar_que_falha_uma_vez)

    with pytest.raises(ErroPersistencia):
        fachada.desfazer_ultima_atualizacao_restaurante()
    assert RepositorioRestaurantesArquivo(caminho).buscar_por_id(1).nome == "RU do CI"

    assert fachada.desfazer_ultima_atualizacao_restaurante() is True
    assert RepositorioRestaurantesArquivo(caminho).buscar_por_id(1).nome == "Restaurante do CI"
