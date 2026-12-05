"""Roteiro de demonstracao executado ao iniciar a CLI."""

from datetime import time

from source.aplicacao.filtros import FiltroRestaurantePorStatus, FiltroUsuarioPorPerfil
from source.aplicacao.usuarios import DadosUsuario
from source.apresentacao.cli.acoes import executar
from source.apresentacao.cli.formatacao import (
    LINHA,
    imprimir_lista,
    imprimir_restaurante,
    imprimir_usuario,
    linha_restaurante,
    linha_usuario,
)
from source.apresentacao.cli.menu_restaurantes import AVISO_SEM_ATUALIZACAO_RESTAURANTE
from source.apresentacao.cli.menu_usuarios import AVISO_SEM_ATUALIZACAO_DESFAZIVEL
from source.apresentacao.cli.relatorios import exibir_resumo, gerar_relatorio
from source.dominio.restaurantes import DadosRestaurante, StatusRestaurante
from source.dominio.usuarios import Perfil


def secao(numero: int, titulo: str) -> None:
    print(f"\n{'=' * 41}\n{numero} - {titulo}\n{'=' * 41}")


def estudante(nome, login, email, senha, matricula, telefone):
    return DadosUsuario(perfil=Perfil.ESTUDANTE.value, nome=nome, login=login,
                        email=email, senha=senha, telefone=telefone,
                        matricula=matricula)


def gestor(nome, login, restaurante_id, telefone):
    return DadosUsuario(perfil=Perfil.GESTOR_RESTAURANTE.value, nome=nome,
                        login=login, email=f"{login}@example.com",
                        senha="Senha@2026", telefone=telefone,
                        restaurante_id=restaurante_id)


def restaurante(nome, localizacao, horario):
    return DadosRestaurante(nome=nome, descricao="Almoços no campus",
                            localizacao=localizacao, telefone="83977770000",
                            horario_limite_agendamento=horario)


def cadastrar_usuario(fachada, dados):
    usuario = executar(lambda: fachada.cadastrar_usuario(dados),
                       f"Cadastro de '{dados.login}' recusado",
                       f"cadastrar '{dados.login}'")
    if usuario is not None:
        print(f"Cadastrado: {usuario.perfil} '{usuario.login}' (id={usuario.id})")
    return usuario


def cadastrar_restaurante(fachada, dados):
    cadastrado = executar(lambda: fachada.cadastrar_restaurante(dados),
                          f"Cadastro de restaurante '{dados.nome}' recusado",
                          f"cadastrar '{dados.nome}'")
    if cadastrado is not None:
        print(f"Cadastrado: restaurante '{cadastrado.nome}' (id={cadastrado.id})")
    return cadastrado


def demonstrar_cadastros(fachada):
    secao(1, "CADASTROS")
    ana = cadastrar_usuario(fachada, estudante(
        "Ana Silva", "anasilva", "ana@example.com", "Senha@2026", "2026001", "83999990000"))
    print("\nTentativa com login e senha fora das regras (todos os motivos de uma vez):")
    cadastrar_usuario(fachada, estudante(
        "Bruno Lima", "bruno123456789", "bruno@example.com", "curta", "2026002",
        "83988880000"))
    ru = cadastrar_restaurante(fachada, restaurante(
        "Restaurante do CI", "Centro de Informática", time(10, 0)))
    cadastrar_restaurante(fachada, restaurante("Sabor da Terra", "CCEN", time(11, 0)))
    carlos = cadastrar_usuario(fachada, gestor("Carlos Souza", "carlossouza", ru.id,
                                               "83966660000"))
    return ana, ru, carlos


def demonstrar_remocao_bloqueada(fachada, ru) -> None:
    secao(2, "REMOÇÃO DE RESTAURANTE COM GESTOR")
    if executar(lambda: fachada.remover_restaurante(ru.id), "Remoção recusada",
                f"remover o restaurante {ru.id}"):
        print(f"Restaurante {ru.id} removido.")


def demonstrar_desfazer_usuario(fachada, ana) -> None:
    secao(3, "ATUALIZAR E DESFAZER USUÁRIO (Command + Memento)")
    for nome in ("Ana Oliveira", "Ana Silva de Oliveira"):
        dados = estudante(nome, "anasilva", "ana.oli@example.com", ana.senha,
                          "2026001", "83999990000")
        executar(lambda: fachada.atualizar_usuario(ana.id, dados),
                 "Atualização recusada", f"atualizar usuário {ana.id}")
        print(f"Atualizado para: {fachada.buscar_usuario(ana.id).nome}")
    for _ in range(2):
        if fachada.desfazer_ultima_atualizacao_usuario():
            print(f"Desfeito. Nome atual: {fachada.buscar_usuario(ana.id).nome}")
        else:
            print(AVISO_SEM_ATUALIZACAO_DESFAZIVEL)


def demonstrar_remocao_usuario(fachada) -> None:
    secao(4, "REMOÇÃO DE USUÁRIO")
    temporario = cadastrar_usuario(fachada, estudante(
        "Usuario Temporario", "tempuser", "temp@example.com", "Senha@2026",
        "2026999", "83900000000"))
    for usuario_id in (temporario.id, 999):
        def remover(alvo=usuario_id):
            fachada.remover_usuario(alvo)
            return True
        if executar(remover, "Remoção recusada", f"remover o usuário {usuario_id}"):
            print(f"Usuário {usuario_id} removido com sucesso.")


def demonstrar_desfazer_restaurante(fachada, ru) -> None:
    secao(5, "ATUALIZAR E DESFAZER RESTAURANTE (Command + Memento)")
    fachada.atualizar_restaurante(ru.id, restaurante("RU do CI", "Centro de Informática",
                                                      time(11, 30)))
    imprimir_restaurante(fachada.buscar_restaurante(ru.id), "Depois da atualização:")
    for _ in range(2):
        if fachada.desfazer_ultima_atualizacao_restaurante():
            imprimir_restaurante(fachada.buscar_restaurante(ru.id), "Depois de desfazer:")
        else:
            print(AVISO_SEM_ATUALIZACAO_RESTAURANTE)


def demonstrar_status(fachada, ru) -> None:
    secao(6, "STATUS DO RESTAURANTE (State)")
    print(f"Restaurante {ru.id}: {fachada.desativar_restaurante(ru.id).status.value}")
    print("Novo gestor para restaurante inativo:")
    cadastrar_usuario(fachada, gestor("Dora Lima", "doralima", ru.id, "83955550000"))
    executar(lambda: fachada.desativar_restaurante(ru.id), "Operação recusada",
             f"desativar o restaurante {ru.id}")
    inativos = fachada.listar_restaurantes(
        FiltroRestaurantePorStatus(StatusRestaurante.INATIVO))
    imprimir_lista("Restaurantes inativos (Strategy):", map(linha_restaurante, inativos))
    print(f"Restaurante {ru.id}: {fachada.ativar_restaurante(ru.id).status.value}")


def demonstrar_notificacoes(fachada, carlos) -> None:
    secao(7, "NOTIFICAÇÕES DO GESTOR (Observer)")
    imprimir_lista(f"Notificações de '{carlos.login}':",
                   (f"  - {n.mensagem}" for n in fachada.listar_notificacoes(carlos.id)))


def demonstrar_filtros(fachada) -> None:
    secao(8, "FILTROS DE LISTAGEM (Strategy)")
    estudantes = fachada.listar_usuarios(FiltroUsuarioPorPerfil(Perfil.ESTUDANTE))
    imprimir_lista("Somente estudantes:", map(linha_usuario, estudantes))
    gestores = fachada.listar_usuarios(FiltroUsuarioPorPerfil(Perfil.GESTOR_RESTAURANTE))
    for usuario in gestores:
        imprimir_usuario(usuario, f"\nGestor {usuario.id}:")


def exibir_relatorio_final(fachada) -> None:
    secao(9, "LISTAGEM DE ENTIDADES")
    imprimir_lista("Usuários armazenados:", map(linha_usuario, fachada.listar_usuarios()))
    imprimir_lista("Restaurantes armazenados:",
                   map(linha_restaurante, fachada.listar_restaurantes()))
    exibir_resumo(fachada)
    print("\n--- Relatório de Acessos ---")
    for formato in ("csv", "html", "pdf"):
        gerar_relatorio(fachada, formato)
    print(LINHA)


def executar_demonstracao(fachada) -> None:
    ana, ru, carlos = demonstrar_cadastros(fachada)
    if None in (ana, ru, carlos):
        # Com armazenamento em arquivo, os exemplos podem ja estar gravados.
        print("\nDemonstração interrompida: os dados de exemplo já existem.")
        exibir_relatorio_final(fachada)
        return
    demonstrar_remocao_bloqueada(fachada, ru)
    demonstrar_desfazer_usuario(fachada, ana)
    demonstrar_remocao_usuario(fachada)
    demonstrar_desfazer_restaurante(fachada, ru)
    demonstrar_status(fachada, ru)
    demonstrar_notificacoes(fachada, carlos)
    demonstrar_filtros(fachada)
    exibir_relatorio_final(fachada)
