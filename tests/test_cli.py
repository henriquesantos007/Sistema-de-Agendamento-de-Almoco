"""Testes da CLI: entradas invalidas, falhas de persistencia e menus."""

import sys
from datetime import time

import pytest

import main
from source.aplicacao.fachada import FacadeSingletonController
from source.apresentacao.cli import entrada, menu_principal
from source.apresentacao.cli import menu_restaurantes, menu_usuarios
from source.dominio.restaurantes import DadosRestaurante
from source.dominio.usuarios import ErroPersistencia
from source.infraestrutura.persistencia.memoria import (
    RepositorioAcessosMemoria,
    RepositorioRestaurantesMemoria,
    RepositorioUsuariosMemoria,
)
from tests.apoio_relatorios import LoggerEmMemoria


def digitar(monkeypatch, *valores):
    """Simula o teclado; ao acabarem as entradas, simula Ctrl+D (EOF)."""
    fila = iter(valores)

    def ler(_rotulo=""):
        try:
            return next(fila)
        except StopIteration:
            raise EOFError

    monkeypatch.setattr("builtins.input", ler)
    monkeypatch.setattr("getpass.getpass", ler)


@pytest.fixture
def fachada():
    FacadeSingletonController.reiniciar()
    fachada = FacadeSingletonController.obter_instancia(
        RepositorioUsuariosMemoria(),
        RepositorioRestaurantesMemoria(),
        RepositorioAcessosMemoria(),
        LoggerEmMemoria(),
    )
    fachada.cadastrar_restaurante(DadosRestaurante(
        nome="Restaurante do CI", localizacao="CI", telefone="83977770000",
        horario_limite_agendamento=time(10, 0),
    ))
    yield fachada
    FacadeSingletonController.reiniciar()


def test_ler_inteiro_deve_recusar_texto_sem_excecao(monkeypatch, capsys):
    digitar(monkeypatch, "abc", "7")

    assert entrada.ler_inteiro("ID") is None
    assert "Valor inválido: 'abc'" in capsys.readouterr().out
    assert entrada.ler_inteiro("ID") == 7


def test_ler_horario(monkeypatch, capsys):
    digitar(monkeypatch, "25:00", "", "11:30")

    assert entrada.ler_horario("Horário") is None
    assert "Horário inválido" in capsys.readouterr().out
    assert entrada.ler_horario("Horário", time(10, 0)) == time(10, 0)
    assert entrada.ler_horario("Horário") == time(11, 30)


def test_escolher_fora_da_lista(monkeypatch, capsys):
    digitar(monkeypatch, "9")

    assert entrada.escolher("Opção", {"a": 1, "b": 2}) is None
    assert "Opção inválida." in capsys.readouterr().out


def test_menu_principal_deve_sair_com_eof_sem_traceback(monkeypatch, capsys, fachada):
    digitar(monkeypatch, "8")

    menu_principal(fachada)

    saida = capsys.readouterr().out
    assert "Opção inválida." in saida
    assert saida.rstrip().endswith("Saindo...")


def test_menu_deve_cadastrar_estudante(monkeypatch, capsys, fachada):
    digitar(monkeypatch, "1", "Ana Silva", "anasilva", "ana@example.com",
            "Senha@2026", "83999990000", "2026001")

    menu_usuarios.cadastrar(fachada)

    assert "Cadastrado: estudante 'anasilva' (id=1)" in capsys.readouterr().out


def test_menu_deve_listar_todos_os_motivos_de_recusa(monkeypatch, capsys, fachada):
    digitar(monkeypatch, "3", "Admin", "admin2026", "admin@example.com", "curta",
            "83999990000")

    menu_usuarios.cadastrar(fachada)

    saida = capsys.readouterr().out
    assert "Cadastro de 'admin2026' recusado:" in saida
    assert "  - login nao pode conter numeros" in saida
    assert "  - senha deve ter no minimo 8 caracteres" in saida


def cadastrar_ana(monkeypatch, fachada):
    digitar(monkeypatch, "1", "Ana Silva", "anasilva", "ana@example.com",
            "Senha@2026", "83999990000", "2026001")
    menu_usuarios.cadastrar(fachada)


def test_falha_ao_atualizar_usuario_deve_ser_informada(monkeypatch, capsys, fachada):
    cadastrar_ana(monkeypatch, fachada)

    def falhar(*_):
        raise ErroPersistencia("disco cheio")

    monkeypatch.setattr(fachada, "atualizar_usuario", falhar)
    digitar(monkeypatch, "1", "Ana Maria", "", "", "")

    menu_usuarios.atualizar(fachada)

    assert ("Falha de persistência ao atualizar usuário 1: disco cheio"
            in capsys.readouterr().out)


def test_falha_ao_remover_usuario_deve_ser_informada(monkeypatch, capsys, fachada):
    cadastrar_ana(monkeypatch, fachada)

    def falhar(*_):
        raise ErroPersistencia("disco cheio")

    monkeypatch.setattr(fachada, "remover_usuario", falhar)
    digitar(monkeypatch, "1")

    menu_usuarios.remover(fachada)

    assert ("Falha de persistência ao remover o usuário 1: disco cheio"
            in capsys.readouterr().out)


def test_atualizar_usuario_mantendo_a_senha(monkeypatch, capsys, fachada):
    cadastrar_ana(monkeypatch, fachada)
    digitar(monkeypatch, "1", "Ana Maria", "", "", "")

    menu_usuarios.atualizar(fachada)

    assert "Usuário atualizado com sucesso." in capsys.readouterr().out
    assert fachada.buscar_usuario(1).nome == "Ana Maria"


def test_buscar_usuario_inexistente(monkeypatch, capsys, fachada):
    digitar(monkeypatch, "99")

    menu_usuarios.buscar(fachada)

    assert "Consulta recusada: Usuário com ID '99' não encontrado." in capsys.readouterr().out


def test_desfazer_usuario_sem_historico(monkeypatch, capsys, fachada):
    menu_usuarios.desfazer(fachada)

    assert ("Aviso: Não há atualização disponível para desfazer."
            in capsys.readouterr().out)


def test_menu_restaurante_consulta_deve_exibir_todos_os_dados(
    monkeypatch, capsys, fachada
):
    """RF08: a consulta devolve nome, localizacao, telefone, horario limite,
    status e data de cadastro."""
    digitar(monkeypatch, "1")

    menu_restaurantes.buscar(fachada)

    saida = capsys.readouterr().out
    assert "- nome: Restaurante do CI" in saida
    assert "- localização: CI" in saida
    assert "- telefone: (83) 97777-0000" in saida
    assert "- horário limite de agendamento: 10:00" in saida
    assert "- status: ATIVO" in saida
    data_cadastro = fachada.buscar_restaurante(1).data_cadastro
    assert f"- data de cadastro: {data_cadastro:%d/%m/%Y %H:%M}" in saida


def test_menu_restaurante_deve_atualizar_e_desfazer(monkeypatch, capsys, fachada):
    digitar(monkeypatch, "1", "RU do CI", "", "", "", "11:30")
    menu_restaurantes.atualizar(fachada)
    menu_restaurantes.desfazer(fachada)
    menu_restaurantes.desfazer(fachada)

    saida = capsys.readouterr().out
    assert "Restaurante atualizado com sucesso." in saida
    assert "Sucesso! A última atualização de restaurante foi revertida." in saida
    assert ("Aviso: Não há atualização de restaurante disponível para desfazer."
            in saida)
    assert fachada.buscar_restaurante(1).nome == "Restaurante do CI"


def test_menu_restaurante_deve_desativar_e_filtrar(monkeypatch, capsys, fachada):
    digitar(monkeypatch, "1", "1", "2")

    menu_restaurantes.desativar(fachada)
    menu_restaurantes.desativar(fachada)
    menu_restaurantes.listar_por_status(fachada)

    saida = capsys.readouterr().out
    assert "Restaurante 1 agora está INATIVO." in saida
    assert "Operação recusada: restaurante ja esta inativo" in saida
    assert "Restaurantes com status INATIVO:" in saida
    assert "  [1] Restaurante do CI | CI" in saida


def test_menu_restaurante_remocao_inexistente(monkeypatch, capsys, fachada):
    digitar(monkeypatch, "99")

    menu_restaurantes.remover(fachada)

    assert "Remoção recusada: restaurante 99 não encontrado." in capsys.readouterr().out


def test_menu_restaurante_cadastro_com_horario_invalido(monkeypatch, capsys, fachada):
    digitar(monkeypatch, "Cantina", "", "CCEN", "83988880000", "meio-dia")

    menu_restaurantes.cadastrar(fachada)

    assert "Horário inválido" in capsys.readouterr().out
    assert fachada.contar_restaurantes() == 1


def test_main_deve_rodar_a_demonstracao_e_sair(monkeypatch, capsys):
    FacadeSingletonController.reiniciar()
    monkeypatch.setattr(sys, "argv", ["main.py"])
    digitar(monkeypatch)
    try:
        main.main()
    finally:
        FacadeSingletonController.reiniciar()

    saida = capsys.readouterr().out
    assert "Armazenamento: memoria" in saida
    assert "Mesma instância da fachada: True" in saida
    assert "Total de entidades cadastradas: 4" in saida
    assert "Senha@2026" not in saida
    assert saida.rstrip().endswith("Saindo...")
