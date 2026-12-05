"""Leitura de dados digitados no terminal, sem derrubar o menu."""

import getpass
from datetime import time
from typing import Dict, Optional, TypeVar

T = TypeVar("T")


def ler_texto(rotulo: str, atual: Optional[str] = None) -> str:
    """Le um texto; com valor atual, ENTER mantem esse valor."""
    sufixo = f" [{atual}]" if atual is not None else ""
    valor = input(f"{rotulo}{sufixo}: ").strip()
    if not valor and atual is not None:
        return atual
    return valor


def ler_senha(rotulo: str = "Senha") -> str:
    return getpass.getpass(f"{rotulo}: ")


def ler_inteiro(rotulo: str) -> Optional[int]:
    texto = input(f"{rotulo}: ").strip()
    try:
        return int(texto)
    except ValueError:
        print(f"Valor inválido: '{texto}'. Informe um número inteiro.")
        return None


def ler_horario(rotulo: str, atual: Optional[time] = None) -> Optional[time]:
    sufixo = f" [{atual.strftime('%H:%M')}]" if atual is not None else ""
    texto = input(f"{rotulo} (HH:MM){sufixo}: ").strip()
    if not texto and atual is not None:
        return atual
    try:
        horas, minutos = texto.split(":")
        return time(int(horas), int(minutos))
    except ValueError:
        print(f"Horário inválido: '{texto}'. Use o formato HH:MM.")
        return None


def escolher(rotulo: str, opcoes: Dict[str, T]) -> Optional[T]:
    """Mostra as opcoes numeradas e devolve a escolhida (ou None)."""
    nomes = list(opcoes)
    for numero, nome in enumerate(nomes, start=1):
        print(f"[ {numero} ] {nome}")
    indice = ler_inteiro(rotulo)
    if indice is None or not 1 <= indice <= len(nomes):
        print("Opção inválida.")
        return None
    return opcoes[nomes[indice - 1]]
