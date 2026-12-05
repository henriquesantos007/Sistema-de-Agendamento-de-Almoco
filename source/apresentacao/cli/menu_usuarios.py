"""Submenu de usuarios: CRUD, filtros, desfazer e notificacoes."""

from typing import Optional

from source.aplicacao.filtros import FiltroUsuarioPorPerfil, FiltroUsuarioPorStatus
from source.aplicacao.usuarios import DadosUsuario
from source.apresentacao.cli.acoes import executar
from source.apresentacao.cli.entrada import (
    escolher,
    ler_inteiro,
    ler_senha,
    ler_texto,
)
from source.apresentacao.cli.formatacao import (
    imprimir_lista,
    imprimir_usuario,
    linha_usuario,
)
from source.apresentacao.cli.menus import executar_menu
from source.dominio.usuarios import Perfil, StatusUsuario

AVISO_SEM_ATUALIZACAO_DESFAZIVEL = (
    "Aviso: Não há atualização disponível para desfazer."
)
PERFIS = {perfil.value: perfil for perfil in Perfil}
STATUS = {status.value: status for status in StatusUsuario}


def listar(fachada) -> None:
    imprimir_lista("Usuários cadastrados:", map(linha_usuario, fachada.listar_usuarios()))


def listar_por_perfil(fachada) -> None:
    perfil = escolher("Perfil", PERFIS)
    if perfil is not None:
        usuarios = fachada.listar_usuarios(FiltroUsuarioPorPerfil(perfil))
        imprimir_lista(f"Usuários com perfil {perfil.value}:", map(linha_usuario, usuarios))


def listar_por_status(fachada) -> None:
    status = escolher("Status", STATUS)
    if status is not None:
        usuarios = fachada.listar_usuarios(FiltroUsuarioPorStatus(status))
        imprimir_lista(f"Usuários com status {status.value}:", map(linha_usuario, usuarios))


def ler_dados_novo_usuario() -> Optional[DadosUsuario]:
    perfil = escolher("Perfil", PERFIS)
    if perfil is None:
        return None
    matricula = restaurante_id = None
    nome, login = ler_texto("Nome"), ler_texto("Login")
    email, senha = ler_texto("E-mail"), ler_senha()
    telefone = ler_texto("Telefone")
    if perfil is Perfil.ESTUDANTE:
        matricula = ler_texto("Matrícula")
    elif perfil is Perfil.GESTOR_RESTAURANTE:
        restaurante_id = ler_inteiro("ID do restaurante")
        if restaurante_id is None:
            return None
    return DadosUsuario(
        perfil=perfil.value, nome=nome, login=login, email=email, senha=senha,
        telefone=telefone, matricula=matricula, restaurante_id=restaurante_id,
    )


def cadastrar(fachada) -> None:
    dados = ler_dados_novo_usuario()
    if dados is None:
        return
    usuario = executar(lambda: fachada.cadastrar_usuario(dados),
                       f"Cadastro de '{dados.login}' recusado",
                       f"cadastrar '{dados.login}'")
    if usuario is not None:
        print(f"Cadastrado: {usuario.perfil} '{usuario.login}' (id={usuario.id})")


def buscar(fachada) -> None:
    usuario_id = ler_inteiro("ID do usuário")
    if usuario_id is None:
        return
    usuario = executar(lambda: fachada.buscar_usuario(usuario_id),
                       "Consulta recusada", f"consultar o usuário {usuario_id}")
    if usuario is not None:
        imprimir_usuario(usuario, f"\nUsuário {usuario.id}:")


def ler_dados_atualizados(usuario) -> DadosUsuario:
    print("(Pressione ENTER para manter o valor atual)")
    nome = ler_texto("Nome", usuario.nome)
    email = ler_texto("E-mail", usuario.email)
    telefone = ler_texto("Telefone", usuario.telefone)
    # Senha vazia mantem o hash atual; o controlador reconhece e nao o refaz.
    senha = ler_senha("Nova senha (ENTER mantém)") or usuario.senha
    return DadosUsuario(
        perfil=usuario.perfil, nome=nome, login=usuario.login, email=email,
        senha=senha, telefone=telefone,
        matricula=getattr(usuario, "matricula", None),
        restaurante_id=getattr(usuario, "restaurante_id", None),
    )


def atualizar(fachada) -> None:
    usuario_id = ler_inteiro("ID do usuário a atualizar")
    if usuario_id is None:
        return
    usuario = executar(lambda: fachada.buscar_usuario(usuario_id),
                       "Atualização recusada", f"consultar o usuário {usuario_id}")
    if usuario is None:
        return
    dados = ler_dados_atualizados(usuario)
    atualizado = executar(lambda: fachada.atualizar_usuario(usuario_id, dados),
                          "Atualização recusada", f"atualizar usuário {usuario_id}")
    if atualizado is not None:
        print("Usuário atualizado com sucesso.")


def remover(fachada) -> None:
    usuario_id = ler_inteiro("ID do usuário a remover")
    if usuario_id is None:
        return
    def remover_e_confirmar() -> bool:
        fachada.remover_usuario(usuario_id)
        return True

    if executar(remover_e_confirmar, "Remoção recusada",
                f"remover o usuário {usuario_id}"):
        print(f"Usuário {usuario_id} removido com sucesso.")


def desfazer(fachada) -> None:
    desfeito = executar(fachada.desfazer_ultima_atualizacao_usuario,
                        "Desfazimento recusado", "desfazer a atualização de usuário")
    if desfeito:
        print("Sucesso! A última atualização de usuário foi revertida.")
    elif desfeito is False:
        print(AVISO_SEM_ATUALIZACAO_DESFAZIVEL)


def ver_notificacoes(fachada) -> None:
    usuario_id = ler_inteiro("ID do usuário")
    if usuario_id is None:
        return
    notificacoes = fachada.listar_notificacoes(usuario_id)
    imprimir_lista(
        f"Notificações do usuário {usuario_id}:",
        (f"  - {n.data_hora:%d/%m %H:%M} {n.mensagem}" for n in notificacoes),
    )


OPCOES = {
    "1": ("Listar todos", listar),
    "2": ("Listar por perfil", listar_por_perfil),
    "3": ("Listar por status", listar_por_status),
    "4": ("Cadastrar", cadastrar),
    "5": ("Buscar por ID", buscar),
    "6": ("Atualizar", atualizar),
    "7": ("Remover", remover),
    "8": ("Desfazer última atualização", desfazer),
    "9": ("Ver notificações de um usuário", ver_notificacoes),
}


def menu_usuarios(fachada) -> None:
    executar_menu("GERENCIAR USUÁRIOS", OPCOES, fachada)
