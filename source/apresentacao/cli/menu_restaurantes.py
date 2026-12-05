"""Submenu de restaurantes: CRUD, status, filtros e desfazer."""

from typing import Optional

from source.aplicacao.filtros import FiltroRestaurantePorStatus
from source.apresentacao.cli.acoes import executar
from source.apresentacao.cli.entrada import escolher, ler_horario, ler_inteiro, ler_texto
from source.apresentacao.cli.formatacao import (
    imprimir_lista,
    imprimir_restaurante,
    linha_restaurante,
)
from source.apresentacao.cli.menus import executar_menu
from source.dominio.restaurantes import DadosRestaurante, StatusRestaurante

AVISO_SEM_ATUALIZACAO_RESTAURANTE = (
    "Aviso: Não há atualização de restaurante disponível para desfazer."
)
STATUS = {status.value: status for status in StatusRestaurante}


def listar(fachada) -> None:
    imprimir_lista("Restaurantes cadastrados:",
                   map(linha_restaurante, fachada.listar_restaurantes()))


def listar_por_status(fachada) -> None:
    status = escolher("Status", STATUS)
    if status is not None:
        restaurantes = fachada.listar_restaurantes(FiltroRestaurantePorStatus(status))
        imprimir_lista(f"Restaurantes com status {status.value}:",
                       map(linha_restaurante, restaurantes))


def ler_dados(atual=None) -> Optional[DadosRestaurante]:
    if atual is not None:
        print("(Pressione ENTER para manter o valor atual)")
    nome = ler_texto("Nome", getattr(atual, "nome", None))
    descricao = ler_texto("Descrição", getattr(atual, "descricao", None))
    localizacao = ler_texto("Localização", getattr(atual, "localizacao", None))
    telefone = ler_texto("Telefone", getattr(atual, "telefone", None))
    horario = ler_horario("Horário limite de agendamento",
                          getattr(atual, "horario_limite_agendamento", None))
    if horario is None:
        return None
    return DadosRestaurante(nome=nome, descricao=descricao, localizacao=localizacao,
                            telefone=telefone, horario_limite_agendamento=horario)


def cadastrar(fachada) -> None:
    dados = ler_dados()
    if dados is None:
        return
    restaurante = executar(lambda: fachada.cadastrar_restaurante(dados),
                           f"Cadastro de restaurante '{dados.nome}' recusado",
                           f"cadastrar '{dados.nome}'")
    if restaurante is not None:
        print(f"Cadastrado: restaurante '{restaurante.nome}' (id={restaurante.id})")


def buscar_por_id(fachada, rotulo: str = "ID do restaurante"):
    restaurante_id = ler_inteiro(rotulo)
    if restaurante_id is None:
        return None
    return executar(lambda: fachada.buscar_restaurante(restaurante_id),
                    "Consulta recusada", f"consultar o restaurante {restaurante_id}")


def buscar(fachada) -> None:
    restaurante = buscar_por_id(fachada)
    if restaurante is not None:
        imprimir_restaurante(restaurante, f"\nRestaurante {restaurante.id}:")


def atualizar(fachada) -> None:
    restaurante = buscar_por_id(fachada, "ID do restaurante a atualizar")
    if restaurante is None:
        return
    dados = ler_dados(restaurante)
    if dados is None:
        return
    restaurante_id = restaurante.id
    if executar(lambda: fachada.atualizar_restaurante(restaurante_id, dados),
                "Atualização recusada", f"atualizar o restaurante {restaurante_id}"):
        print("Restaurante atualizado com sucesso.")


def ativar(fachada) -> None:
    _mudar_status(fachada, "ativar", fachada.ativar_restaurante)


def desativar(fachada) -> None:
    _mudar_status(fachada, "desativar", fachada.desativar_restaurante)


def _mudar_status(fachada, verbo: str, operacao) -> None:
    restaurante_id = ler_inteiro(f"ID do restaurante a {verbo}")
    if restaurante_id is None:
        return
    restaurante = executar(lambda: operacao(restaurante_id), "Operação recusada",
                           f"{verbo} o restaurante {restaurante_id}")
    if restaurante is not None:
        print(f"Restaurante {restaurante.id} agora está {restaurante.status.value}.")


def remover(fachada) -> None:
    restaurante_id = ler_inteiro("ID do restaurante a remover")
    if restaurante_id is None:
        return
    removido = executar(lambda: fachada.remover_restaurante(restaurante_id),
                        "Remoção recusada", f"remover o restaurante {restaurante_id}")
    if removido:
        print(f"Restaurante {restaurante_id} removido.")
    elif removido is False:
        print(f"Remoção recusada: restaurante {restaurante_id} não encontrado.")


def desfazer(fachada) -> None:
    desfeito = executar(fachada.desfazer_ultima_atualizacao_restaurante,
                        "Desfazimento recusado",
                        "desfazer a atualização de restaurante")
    if desfeito:
        print("Sucesso! A última atualização de restaurante foi revertida.")
    elif desfeito is False:
        print(AVISO_SEM_ATUALIZACAO_RESTAURANTE)


OPCOES = {
    "1": ("Listar todos", listar),
    "2": ("Listar por status", listar_por_status),
    "3": ("Cadastrar", cadastrar),
    "4": ("Buscar por ID", buscar),
    "5": ("Atualizar", atualizar),
    "6": ("Ativar", ativar),
    "7": ("Desativar", desativar),
    "8": ("Remover", remover),
    "9": ("Desfazer última atualização", desfazer),
}


def menu_restaurantes(fachada) -> None:
    executar_menu("GERENCIAR RESTAURANTES", OPCOES, fachada)
