from unittest.mock import Mock

from source.aplicacao.comandos.comando_atualizar_usuario import (
    CHAVE_HISTORICO_USUARIO,
    ComandoAtualizarUsuario,
)
from source.aplicacao.usuarios.dados_usuario import DadosUsuario
from source.dominio.memento import MementoEntidade
from source.dominio.usuarios.usuario import DadosBasicosUsuario, Estudante


def estudante() -> Estudante:
    return Estudante(
        DadosBasicosUsuario(nome="Ana", login="ana", email="ana@example.com",
                            senha="hash", telefone="83999999999", id=1),
        matricula="2026001",
    )


def dados() -> DadosUsuario:
    return DadosUsuario(
        perfil="estudante", nome="Ana Modificada", login="ana",
        email="ana.mod@example.com", senha="NovaSenha123!",
        telefone="83988888888", matricula="2026001",
    )


def test_comando_captura_memento_executa_e_restaura_pelo_id():
    usuario = estudante()
    controlador = Mock()
    controlador.buscar_por_id.return_value = usuario
    controlador.atualizar.return_value = usuario
    controlador.regravar.return_value = usuario
    comando = ComandoAtualizarUsuario(controlador, 1, dados())

    memento = comando.capturar_memento()
    assert isinstance(memento, MementoEntidade)
    assert comando.executar() is usuario
    controlador.atualizar.assert_called_once_with(1, comando._dados_novos)

    usuario.nome = "Ana Modificada"
    usuario.matricula = "valor-mutado"
    assert comando.desfazer(memento) is usuario

    assert usuario.nome == "Ana"
    assert usuario.matricula == "2026001"
    controlador.regravar.assert_called_once_with(usuario)


def test_comando_nao_guarda_o_objeto_alvo_nem_o_memento():
    usuario = estudante()
    controlador = Mock()
    controlador.buscar_por_id.return_value = usuario
    comando = ComandoAtualizarUsuario(controlador, 1, dados())

    comando.capturar_memento()
    comando.executar()

    guardados = vars(comando).values()
    assert not any(isinstance(valor, (Estudante, MementoEntidade)) for valor in guardados)
    assert comando.alvo_id == 1
    assert comando.chave_historico == CHAVE_HISTORICO_USUARIO
