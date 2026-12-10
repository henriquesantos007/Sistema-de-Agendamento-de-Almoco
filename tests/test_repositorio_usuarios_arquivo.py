import os
import pickle

import pytest

from source.dominio.usuarios.excecoes import ErroPersistencia
from source.dominio.usuarios.usuario import Administrador, DadosBasicosUsuario
from source.infraestrutura.persistencia.arquivo import RepositorioUsuariosArquivo


def novo_admin(indice):
    return Administrador(
        DadosBasicosUsuario(
            nome=f"Admin {indice}",
            login=f"admin{indice}",
            email=f"admin{indice}@example.com",
            senha="hash",
            telefone=f"8399999000{indice}",
        ),
    )


@pytest.mark.parametrize(
    "conteudo",
    [
        b"arquivo corrompido",
        pickle.dumps({"versao": 999, "proximo_id": 1, "usuarios": []}),
        pickle.dumps({"versao": 1, "usuarios": []}),
    ],
)
def test_deve_rejeitar_arquivo_corrompido_ou_incompativel(tmp_path, conteudo):
    caminho = tmp_path / "usuarios.bin"
    caminho.write_bytes(conteudo)

    with pytest.raises(ErroPersistencia):
        RepositorioUsuariosArquivo(caminho)


def test_falha_de_serializacao_reverte_cadastro_e_remove_temporario(
    tmp_path,
    monkeypatch,
):
    caminho = tmp_path / "usuarios.bin"
    repositorio = RepositorioUsuariosArquivo(caminho)

    def falhar_serializacao(*args, **kwargs):
        raise TypeError("objeto nao serializavel")

    monkeypatch.setattr(pickle, "dump", falhar_serializacao)

    usuario = novo_admin(1)
    with pytest.raises(ErroPersistencia, match="serializar"):
        repositorio.adicionar(usuario)

    assert repositorio.listar_todos() == []
    assert usuario.id is None
    assert not caminho.with_name("usuarios.bin.tmp").exists()


def test_falha_na_troca_preserva_arquivo_original_e_remove_temporario(
    tmp_path,
    monkeypatch,
):
    caminho = tmp_path / "usuarios.bin"
    repositorio = RepositorioUsuariosArquivo(caminho)
    primeiro = repositorio.adicionar(novo_admin(1))

    def falhar_troca(*args, **kwargs):
        raise OSError("troca recusada")

    monkeypatch.setattr(os, "replace", falhar_troca)

    segundo = novo_admin(2)
    with pytest.raises(ErroPersistencia, match="gravar"):
        repositorio.adicionar(segundo)

    reaberto = RepositorioUsuariosArquivo(caminho)
    assert [usuario.id for usuario in reaberto.listar_todos()] == [primeiro.id]
    assert segundo.id is None
    assert not caminho.with_name("usuarios.bin.tmp").exists()
