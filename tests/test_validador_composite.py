"""Testes do padrao Composite nos validadores de usuario."""

from source.aplicacao.usuarios import DadosUsuario
from source.aplicacao.usuarios.validador_usuario import (
    ValidadorDadosObrigatorios,
    ValidadorLogin,
    ValidadorUsuario,
    ValidadorUsuarioBase,
)
from source.infraestrutura.persistencia.memoria import RepositorioUsuariosMemoria


class ValidadorQueSempreRecusa(ValidadorUsuarioBase):
    def __init__(self, motivo: str) -> None:
        self.motivo = motivo

    def validar(self, dados, repositorio, id_ignorado: int = None):
        return [self.motivo]


def dados_invalidos() -> DadosUsuario:
    return DadosUsuario(
        perfil="administrador",
        nome="",
        login="",
        email="admin@example.com",
        senha="Senha@2026",
        telefone="83999990000",
    )


def test_composicao_deve_ter_a_mesma_interface_das_folhas():
    assert isinstance(ValidadorUsuario([]), ValidadorUsuarioBase)


def test_composicao_vazia_nao_deve_recusar():
    assert ValidadorUsuario([]).validar(dados_invalidos(), RepositorioUsuariosMemoria()) == []


def test_composicao_deve_reunir_os_motivos_das_folhas_na_ordem():
    validador = ValidadorUsuario([ValidadorDadosObrigatorios(), ValidadorLogin()])

    erros = validador.validar(dados_invalidos(), RepositorioUsuariosMemoria())

    assert erros == ["nome e obrigatorio", "login e obrigatorio"]


def test_composicao_deve_aceitar_outra_composicao_como_filha():
    interna = ValidadorUsuario(
        [ValidadorQueSempreRecusa("a"), ValidadorQueSempreRecusa("b")]
    )
    externa = ValidadorUsuario([interna, ValidadorQueSempreRecusa("c")])

    erros = externa.validar(dados_invalidos(), RepositorioUsuariosMemoria())

    assert erros == ["a", "b", "c"]
