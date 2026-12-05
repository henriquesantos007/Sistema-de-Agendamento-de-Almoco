"""Laco generico dos menus da CLI."""

from typing import Callable, Dict, Tuple

OpcoesMenu = Dict[str, Tuple[str, Callable]]
OPCAO_VOLTAR = "0"


def executar_menu(titulo: str, opcoes: OpcoesMenu, fachada,
                  rotulo_voltar: str = "Voltar ao menu principal") -> None:
    """Mostra o menu ate o usuario escolher 0."""
    while True:
        print(f"\n--- {titulo} ---")
        for chave, (descricao, _) in opcoes.items():
            print(f"[ {chave} ] {descricao}")
        print(f"[ {OPCAO_VOLTAR} ] {rotulo_voltar}")

        escolha = input("Escolha uma opção: ").strip()
        if escolha == OPCAO_VOLTAR:
            return
        if escolha not in opcoes:
            print("Opção inválida.")
            continue
        _, acao = opcoes[escolha]
        acao(fachada)
