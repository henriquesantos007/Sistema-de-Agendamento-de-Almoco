"""Formatacao das entidades para exibicao no terminal."""

from datetime import datetime, time
from typing import Iterable, Optional

from source.dominio.usuarios import Perfil, normalizar_telefone

LINHA = "-" * 41
SENHA_OCULTA = "(oculta)"


def formatar_telefone(telefone: Optional[str]) -> str:
    """Aplica a mascara (XX) XXXXX-XXXX ou (XX) XXXX-XXXX."""
    if not telefone:
        return "Não informado"
    numeros = normalizar_telefone(telefone)
    if len(numeros) == 11:
        return f"({numeros[:2]}) {numeros[2:7]}-{numeros[7:]}"
    if len(numeros) == 10:
        return f"({numeros[:2]}) {numeros[2:6]}-{numeros[6:]}"
    return telefone


def formatar_horario(horario: Optional[time]) -> str:
    return horario.strftime("%H:%M") if horario else "Não informado"


def formatar_data_hora(momento: Optional[datetime]) -> str:
    return momento.strftime("%d/%m/%Y %H:%M") if momento else "Não informada"


def linha_usuario(usuario) -> str:
    return f"  [{usuario.id}] {usuario.perfil} | {usuario.login} | {usuario.email}"


def linha_restaurante(restaurante) -> str:
    return f"  [{restaurante.id}] {restaurante.nome} | {restaurante.localizacao}"


def imprimir_lista(titulo: str, linhas: Iterable[str]) -> None:
    linhas = list(linhas)
    print(f"\n{titulo}")
    if not linhas:
        print("  (nenhum)")
    for linha in linhas:
        print(linha)


def imprimir_usuario(usuario, titulo: str) -> None:
    print(titulo)
    print(f"- perfil: {usuario.perfil}")
    print(f"- nome: {usuario.nome}")
    print(f"- login: {usuario.login}")
    print(f"- email: {usuario.email}")
    print(f"- senha: {SENHA_OCULTA}")
    print(f"- telefone: {formatar_telefone(usuario.telefone)}")
    print(f"- status: {usuario.status.value}")
    if usuario.perfil == Perfil.ESTUDANTE.value:
        print(f"- matrícula: {usuario.matricula}")
    elif usuario.perfil == Perfil.GESTOR_RESTAURANTE.value:
        print(f"- id do restaurante: {usuario.restaurante_id}")


def imprimir_restaurante(restaurante, titulo: str) -> None:
    print(titulo)
    print(f"- nome: {restaurante.nome}")
    print(f"- descrição: {restaurante.descricao or 'Não informada'}")
    print(f"- localização: {restaurante.localizacao}")
    print(f"- telefone: {formatar_telefone(restaurante.telefone)}")
    print(
        "- horário limite de agendamento: "
        f"{formatar_horario(restaurante.horario_limite_agendamento)}"
    )
    print(f"- status: {restaurante.status.value}")
    # RF08: a consulta devolve tambem a data de cadastro.
    print(f"- data de cadastro: {formatar_data_hora(restaurante.data_cadastro)}")
