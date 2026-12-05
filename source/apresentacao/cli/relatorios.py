"""Resumo de entidades e relatorio de acessos na CLI."""

from source.aplicacao.relatorios import FormatoRelatorioInvalido
from source.apresentacao.cli.entrada import ler_texto
from source.dominio.excecoes import ErroPersistenciaBase


def exibir_resumo(fachada) -> None:
    print("\n--- Resumo de Entidades ---")
    print(f"Usuários cadastrados: {fachada.contar_usuarios()}")
    print(f"Restaurantes cadastrados: {fachada.contar_restaurantes()}")
    print(f"Total de entidades cadastradas: {fachada.contar_total_entidades()}")


def gerar_relatorio(fachada, formato: str) -> None:
    try:
        documento = fachada.gerar_relatorio_acessos(formato)
    except FormatoRelatorioInvalido as erro:
        print(f"Relatório de acessos em '{formato}' recusado: {erro}")
        return
    except ErroPersistenciaBase as erro:
        print(f"Falha de persistência ao gerar o relatório de acessos: {erro}")
        return
    print(f"Relatório de acessos em {documento.formato.upper()}:")
    # O CSV usa "\r\n" (RFC 4180); no terminal basta uma quebra por linha.
    print(documento.conteudo.replace("\r\n", "\n"))


def relatorio_de_acessos(fachada) -> None:
    gerar_relatorio(fachada, ler_texto("Formato (html ou csv)"))
