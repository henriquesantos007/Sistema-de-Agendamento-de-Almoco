"""Testes do padrao Strategy nos filtros de listagem (RF22 e RF23)."""

from datetime import time

import pytest

from source.aplicacao.fachada import FacadeSingletonController
from source.aplicacao.filtros import (
    EstrategiaFiltro,
    FiltroRestaurantePorStatus,
    FiltroUsuarioPorPerfil,
    FiltroUsuarioPorStatus,
    SemFiltro,
    filtrar,
)
from source.aplicacao.usuarios import DadosUsuario
from source.dominio.restaurantes import (
    DadosRestaurante,
    EstadoPendente,
    StatusRestaurante,
)
from source.dominio.usuarios import Perfil, StatusUsuario
from source.infraestrutura.persistencia.memoria import (
    RepositorioAcessosMemoria,
    RepositorioRestaurantesMemoria,
    RepositorioUsuariosMemoria,
)
from tests.apoio_relatorios import LoggerEmMemoria


class FiltroPares(EstrategiaFiltro[int]):
    def aceita(self, item: int) -> bool:
        return item % 2 == 0


def dados_restaurante(nome):
    return DadosRestaurante(
        nome=nome, localizacao="CI", telefone="83977770000",
        horario_limite_agendamento=time(10, 30),
    )


def dados_usuario(perfil, login, telefone, **extras):
    return DadosUsuario(
        perfil=perfil, nome=login.title(), login=login,
        email=f"{login}@example.com", senha="Senha@2026",
        telefone=telefone, **extras,
    )


@pytest.fixture
def fachada():
    FacadeSingletonController.reiniciar()
    fachada = FacadeSingletonController.obter_instancia(
        RepositorioUsuariosMemoria(),
        RepositorioRestaurantesMemoria(),
        RepositorioAcessosMemoria(),
        LoggerEmMemoria(),
    )
    fachada.cadastrar_restaurante(dados_restaurante("Restaurante do CI"))
    fachada.cadastrar_restaurante(dados_restaurante("Sabor da Terra"))
    fachada.cadastrar_restaurante(dados_restaurante("Cantina"))
    fachada.desativar_restaurante(2)
    fachada.cadastrar_usuario(
        dados_usuario("estudante", "ana", "83999990001", matricula="2026001")
    )
    fachada.cadastrar_usuario(
        dados_usuario("gestor_restaurante", "carlos", "83999990002", restaurante_id=1)
    )
    fachada.cadastrar_usuario(dados_usuario("administrador", "admin", "83999990003"))
    fachada.cadastrar_usuario(
        dados_usuario("estudante", "bia", "83999990004", matricula="2026002")
    )
    yield fachada
    FacadeSingletonController.reiniciar()


def test_filtrar_sem_estrategia_deve_devolver_todos_na_ordem():
    assert filtrar([3, 1, 2], None) == [3, 1, 2]
    assert filtrar([3, 1, 2], SemFiltro()) == [3, 1, 2]


def test_filtrar_deve_usar_a_estrategia_informada():
    assert filtrar([1, 2, 3, 4], FiltroPares()) == [2, 4]


def test_deve_listar_usuarios_por_perfil_na_ordem_de_cadastro(fachada):
    estudantes = fachada.listar_usuarios(FiltroUsuarioPorPerfil(Perfil.ESTUDANTE))

    assert [u.login for u in estudantes] == ["ana", "bia"]


def test_deve_listar_gestores(fachada):
    gestores = fachada.listar_usuarios(FiltroUsuarioPorPerfil(Perfil.GESTOR_RESTAURANTE))

    assert [u.login for u in gestores] == ["carlos"]


def test_deve_listar_usuarios_por_status(fachada):
    assert len(fachada.listar_usuarios(FiltroUsuarioPorStatus(StatusUsuario.ATIVO))) == 4
    assert fachada.listar_usuarios(FiltroUsuarioPorStatus(StatusUsuario.BLOQUEADO)) == []


def test_deve_listar_restaurantes_por_status(fachada):
    ativos = fachada.listar_restaurantes(FiltroRestaurantePorStatus(StatusRestaurante.ATIVO))
    inativos = fachada.listar_restaurantes(
        FiltroRestaurantePorStatus(StatusRestaurante.INATIVO)
    )

    assert [r.id for r in ativos] == [1, 3]
    assert [r.nome for r in inativos] == ["Sabor da Terra"]


def test_deve_listar_restaurantes_pendentes(fachada):
    fachada.buscar_restaurante(3)._mudar_estado(EstadoPendente())

    pendentes = fachada.listar_restaurantes(
        FiltroRestaurantePorStatus(StatusRestaurante.PENDENTE)
    )

    assert [r.id for r in pendentes] == [3]


def test_listagem_sem_filtro_deve_continuar_trazendo_todos(fachada):
    assert len(fachada.listar_usuarios()) == 4
    assert len(fachada.listar_restaurantes()) == 3


def test_filtro_nao_deve_alterar_a_contagem_de_entidades(fachada):
    fachada.listar_restaurantes(FiltroRestaurantePorStatus(StatusRestaurante.INATIVO))

    assert fachada.contar_total_entidades() == 7
