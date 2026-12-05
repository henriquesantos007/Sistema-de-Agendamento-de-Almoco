"""Testes do Invoker generico e do Caretaker (ZeladorMementos)."""

from datetime import time

import pytest

from source.aplicacao.comandos import (
    CHAVE_HISTORICO_RESTAURANTE,
    CHAVE_HISTORICO_USUARIO,
    Comando,
    ComandoDesfazivel,
    InvocadorComandos,
    ZeladorMementos,
)
from source.aplicacao.fachada import FacadeSingletonController
from source.aplicacao.usuarios import DadosUsuario
from source.dominio.memento import MementoEntidade
from source.dominio.restaurantes import DadosRestaurante
from source.infraestrutura.persistencia.memoria import (
    RepositorioAcessosMemoria,
    RepositorioRestaurantesMemoria,
    RepositorioUsuariosMemoria,
)
from tests.apoio_relatorios import LoggerEmMemoria


class ComandoSimples(Comando):
    def executar(self):
        return "feito"


class ComandoEspiao(ComandoDesfazivel):
    chave_historico = "teste"

    def __init__(self, alvo_id=1, falhar_ao_executar=False, falhar_ao_desfazer=False):
        self._alvo_id = alvo_id
        self.falhar_ao_executar = falhar_ao_executar
        self.falhar_ao_desfazer = falhar_ao_desfazer
        self.ordem = []
        self.desfeito_com = None

    @property
    def alvo_id(self):
        return self._alvo_id

    def capturar_memento(self):
        self.ordem.append("memento")
        return MementoEntidade({"valor": "antes"}, object, self._alvo_id)

    def executar(self):
        self.ordem.append("executar")
        if self.falhar_ao_executar:
            raise ValueError("recusado")
        return "atualizado"

    def desfazer(self, memento):
        if self.falhar_ao_desfazer:
            raise OSError("disco cheio")
        self.desfeito_com = memento
        return "desfeito"


def test_invocador_deve_executar_comando_simples_sem_historico():
    zelador = ZeladorMementos()
    invocador = InvocadorComandos(zelador)

    assert invocador.executar(ComandoSimples()) == "feito"
    assert invocador.desfazer_ultimo("teste") is False


def test_invocador_deve_capturar_o_memento_antes_de_executar():
    zelador = ZeladorMementos()
    comando = ComandoEspiao()

    InvocadorComandos(zelador).executar(comando)

    assert comando.ordem == ["memento", "executar"]
    entrada = zelador.consultar("teste")
    assert entrada.comando is comando
    assert isinstance(entrada.memento, MementoEntidade)


def test_comando_recusado_nao_deve_substituir_o_historico():
    zelador = ZeladorMementos()
    invocador = InvocadorComandos(zelador)
    valido = ComandoEspiao()
    invocador.executar(valido)

    with pytest.raises(ValueError):
        invocador.executar(ComandoEspiao(falhar_ao_executar=True))

    assert zelador.consultar("teste").comando is valido


def test_desfazer_deve_entregar_o_memento_guardado_e_consumir_a_entrada():
    zelador = ZeladorMementos()
    invocador = InvocadorComandos(zelador)
    comando = ComandoEspiao()
    invocador.executar(comando)
    memento = zelador.consultar("teste").memento

    assert invocador.desfazer_ultimo("teste") is True
    assert comando.desfeito_com is memento
    assert invocador.desfazer_ultimo("teste") is False


def test_falha_ao_desfazer_deve_manter_a_entrada_para_nova_tentativa():
    zelador = ZeladorMementos()
    invocador = InvocadorComandos(zelador)
    comando = ComandoEspiao(falhar_ao_desfazer=True)
    invocador.executar(comando)

    with pytest.raises(OSError):
        invocador.desfazer_ultimo("teste")

    comando.falhar_ao_desfazer = False
    assert invocador.desfazer_ultimo("teste") is True


def test_zelador_deve_descartar_somente_o_alvo_informado():
    zelador = ZeladorMementos()
    invocador = InvocadorComandos(zelador)
    invocador.executar(ComandoEspiao(alvo_id=1))

    invocador.descartar_historico("teste", 2)
    assert zelador.consultar("teste") is not None

    invocador.descartar_historico("teste", 1)
    assert zelador.consultar("teste") is None


def test_zelador_deve_manter_um_historico_por_chave():
    zelador = ZeladorMementos()
    usuario, restaurante = ComandoEspiao(), ComandoEspiao()
    usuario.chave_historico = CHAVE_HISTORICO_USUARIO
    restaurante.chave_historico = CHAVE_HISTORICO_RESTAURANTE
    invocador = InvocadorComandos(zelador)

    invocador.executar(usuario)
    invocador.executar(restaurante)

    assert zelador.consultar(CHAVE_HISTORICO_USUARIO).comando is usuario
    assert zelador.consultar(CHAVE_HISTORICO_RESTAURANTE).comando is restaurante


@pytest.fixture
def fachada():
    FacadeSingletonController.reiniciar()
    usuarios = RepositorioUsuariosMemoria()
    fachada = FacadeSingletonController.obter_instancia(
        usuarios, RepositorioRestaurantesMemoria(), RepositorioAcessosMemoria(),
        LoggerEmMemoria(),
    )
    yield fachada, usuarios
    FacadeSingletonController.reiniciar()


def test_toda_escrita_da_fachada_deve_passar_pelo_invocador(fachada, monkeypatch):
    fachada, _ = fachada
    executados = []
    executar_original = fachada._invocador.executar

    def registrar(comando):
        executados.append(type(comando).__name__)
        return executar_original(comando)

    monkeypatch.setattr(fachada._invocador, "executar", registrar)
    fachada.cadastrar_restaurante(DadosRestaurante(
        nome="RU", localizacao="CI", telefone="83977770000",
        horario_limite_agendamento=time(10, 0),
    ))
    dados = DadosUsuario(perfil="administrador", nome="Ana", login="ana",
                         email="ana@example.com", senha="Senha@2026",
                         telefone="83999990000")
    usuario = fachada.cadastrar_usuario(dados)
    fachada.atualizar_usuario(usuario.id, dados)
    fachada.remover_usuario(usuario.id)
    fachada.atualizar_restaurante(1, DadosRestaurante(
        nome="RU do CI", localizacao="CI", telefone="83977770000",
        horario_limite_agendamento=time(10, 0),
    ))
    fachada.desativar_restaurante(1)
    fachada.ativar_restaurante(1)
    fachada.remover_restaurante(1)

    assert executados == [
        "ComandoCadastrarRestaurante",
        "ComandoCadastrarUsuario",
        "ComandoAtualizarUsuario",
        "ComandoRemoverUsuario",
        "ComandoAtualizarRestaurante",
        "ComandoDesativarRestaurante",
        "ComandoAtivarRestaurante",
        "ComandoRemoverRestaurante",
    ]


def test_atualizacao_altera_a_entidade_no_lugar_e_so_o_memento_guarda_o_estado(fachada):
    fachada, usuarios = fachada
    usuario = fachada.cadastrar_usuario(DadosUsuario(
        perfil="administrador", nome="Ana", login="ana", email="ana@example.com",
        senha="Senha@2026", telefone="83999990000",
    ))

    fachada.atualizar_usuario(usuario.id, DadosUsuario(
        perfil="administrador", nome="Ana Maria", login="ana",
        email="ana@example.com", senha=usuario.senha, telefone="83999990000",
    ))

    # Nenhuma copia do estado antigo fica no repositorio: o objeto gravado e o
    # mesmo, ja alterado. O unico caminho de volta e o memento do zelador.
    assert usuarios.buscar_por_id(usuario.id) is usuario
    assert usuario.nome == "Ana Maria"
    assert fachada.desfazer_ultima_atualizacao_usuario() is True
    assert usuarios.buscar_por_id(usuario.id).nome == "Ana"
