"""Ponto de entrada: monta as dependencias e inicia a CLI."""

import argparse

from source.aplicacao.fachada import FacadeSingletonController
from source.apresentacao.cli import executar_demonstracao, menu_principal
from source.dominio.excecoes import ErroPersistenciaBase
from source.infraestrutura.logs import criar_adaptador_logging
from source.infraestrutura.persistencia.fabrica_repositorios import (
    FabricaRepositorios,
    FabricaRepositoriosArquivo,
    FabricaRepositoriosMemoria,
)

ARMAZENAMENTO_MEMORIA = "memoria"
ARMAZENAMENTO_ARQUIVO = "arquivo"
ARMAZENAMENTOS = (ARMAZENAMENTO_MEMORIA, ARMAZENAMENTO_ARQUIVO)


def ler_argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Cadastro de usuários e restaurantes")
    parser.add_argument(
        "--armazenamento",
        choices=ARMAZENAMENTOS,
        default=ARMAZENAMENTO_MEMORIA,
        help="Mecanismo de persistência (padrão: memoria)",
    )
    parser.add_argument(
        "--caminho",
        default=None,
        help="Arquivo de usuários (padrão: dados/usuarios.bin)",
    )
    parser.add_argument(
        "--caminho-restaurantes",
        default=None,
        help="Arquivo de restaurantes (padrão: dados/restaurantes.bin)",
    )
    parser.add_argument(
        "--caminho-acessos",
        default=None,
        help="Arquivo de registros de acesso (padrão: dados/acessos.jsonl)",
    )
    return parser.parse_args()


def escolher_fabrica(argumentos: argparse.Namespace) -> FabricaRepositorios:
    if argumentos.armazenamento == ARMAZENAMENTO_ARQUIVO:
        return FabricaRepositoriosArquivo(
            caminho_usuarios=argumentos.caminho,
            caminho_restaurantes=argumentos.caminho_restaurantes,
            caminho_acessos=argumentos.caminho_acessos,
        )
    return FabricaRepositoriosMemoria()


def main():
    argumentos = ler_argumentos()

    fabrica = escolher_fabrica(argumentos)

    try:
        fachada = FacadeSingletonController.obter_instancia(
            fabrica.criar_repositorio_usuarios(),
            fabrica.criar_repositorio_restaurantes(),
            fabrica.criar_repositorio_acessos(),
            criar_adaptador_logging(),
        )
    except ErroPersistenciaBase as erro:
        print(f"Não foi possível iniciar o armazenamento: {erro}")
        return

    print(f"Armazenamento: {argumentos.armazenamento}")
    
    mesma_fachada = FacadeSingletonController.obter_instancia() is fachada
    print(f"Mesma instância da fachada: {mesma_fachada}\n")

    executar_demonstracao(fachada)
    menu_principal(fachada)


if __name__ == "__main__":
    main()