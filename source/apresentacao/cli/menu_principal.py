"""Menu principal da CLI."""

from source.apresentacao.cli.menu_restaurantes import menu_restaurantes
from source.apresentacao.cli.menu_usuarios import menu_usuarios
from source.apresentacao.cli.menus import executar_menu
from source.apresentacao.cli.relatorios import exibir_resumo, relatorio_de_acessos

OPCOES = {
    "1": ("Gerenciar usuários", menu_usuarios),
    "2": ("Gerenciar restaurantes", menu_restaurantes),
    "3": ("Resumo de entidades", exibir_resumo),
    "4": ("Relatório de acessos", relatorio_de_acessos),
}


def menu_principal(fachada) -> None:
    """Executa o menu ate o usuario sair, inclusive por Ctrl+D/Ctrl+Z ou Ctrl+C."""
    try:
        executar_menu("SISTEMA GESTOR DE ALMOÇOS", OPCOES, fachada,
                      rotulo_voltar="Sair do sistema")
    except (EOFError, KeyboardInterrupt):
        print()
    print("Saindo...")
