"""Execucao das operacoes da fachada com o tratamento de erros da CLI."""

from typing import Callable, Optional, TypeVar

from source.aplicacao.restaurantes import DadosRestauranteInvalidos
from source.aplicacao.usuarios import DadosUsuarioInvalidos
from source.dominio.excecoes import ErroPersistenciaBase

T = TypeVar("T")


def executar(acao: Callable[[], T], recusa: str, falha: str) -> Optional[T]:
    """Executa a acao e mostra o motivo de recusa ou de falha sem encerrar.

    ``recusa`` prefixa a mensagem quando a regra de negocio recusa a operacao
    (ex.: "Remoção recusada"); ``falha`` completa "Falha de persistência ao ..."
    (ex.: "remover o usuário 2"), como pede a NF-CON-01.
    """
    try:
        return acao()
    except (DadosUsuarioInvalidos, DadosRestauranteInvalidos) as erro:
        print(f"{recusa}:")
        for mensagem in erro.erros:
            print(f"  - {mensagem}")
    except ErroPersistenciaBase as erro:
        print(f"Falha de persistência ao {falha}: {erro}")
    except (LookupError, ValueError) as erro:
        print(f"{recusa}: {erro}")
    return None
