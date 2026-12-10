"""Testes de desempenho dos requisitos NF-DES-01 e NF-DES-02.

Os cenarios das specs pedem a medicao com ``time.perf_counter`` sobre um
volume de 10.000 usuarios, nos dois mecanismos de armazenamento.

Duas decisoes de montagem do cenario:

- O estado inicial ("ja existem 10.000 usuarios") e montado direto no
  repositorio, e nao por 10.000 chamadas da fachada. Cada cadastro gera um
  hash PBKDF2 de 600.000 iteracoes (NF-SEG-02), que custa ~0,5 s; pela
  fachada o preparo levaria mais de uma hora. A medicao em si passa pela
  fachada, que e o caminho de producao.
- O repositorio de arquivo regrava o arquivo inteiro a cada ``adicionar``;
  usa-lo 10.000 vezes seria O(n^2) em bytes. O estado inicial e gravado uma
  unica vez com ``_salvar``, como ja fazem os testes de desfazimento.

Margem observada: o cadastro gasta ~0,6 s, dos quais ~0,5 s sao o hash
PBKDF2 exigido pela NF-SEG-02 -- custo constante, independente do volume.
Os 10.000 usuarios respondem por ~0,1 s. Se este teste falhar por pouco,
o gargalo e o numero de iteracoes do hash, nao a quantidade de usuarios.
"""

import time

import pytest

from source.aplicacao.fachada.facade_singleton_controller import (
    FacadeSingletonController,
)
from source.aplicacao.usuarios.dados_usuario import DadosUsuario
from source.dominio.usuarios.senha import gerar_hash_senha
from source.dominio.usuarios.usuario import DadosBasicosUsuario, Estudante
from source.infraestrutura.logs import criar_adaptador_logging
from source.infraestrutura.persistencia.arquivo import RepositorioUsuariosArquivo
from source.infraestrutura.persistencia.memoria.repositorio_acessos_memoria import (
    RepositorioAcessosMemoria,
)
from source.infraestrutura.persistencia.memoria.repositorio_restaurantes_memoria import (
    RepositorioRestaurantesMemoria,
)
from source.infraestrutura.persistencia.memoria.repositorio_usuarios_memoria import (
    RepositorioUsuariosMemoria,
)

QUANTIDADE = 10_000

# Limites dos cenarios das specs.
LIMITE_CADASTRO = 1.0  # NF-DES-01
LIMITE_LISTAGEM = 0.100  # NF-DES-02
LIMITE_CARGA = 1.0  # NF-DES-02

LETRAS = "abcdefghijklmnopqrstuvwxyz"

NOVO_USUARIO = DadosUsuario(
    perfil="estudante",
    nome="Victor",
    login="victor",
    email="victor@ci.ufpb.br",
    senha="Reserva#2026",
    telefone="83999990000",
    matricula="2026001",
)


def _login_de_apoio(indice: int) -> str:
    """Login unico, so com letras e dentro de 12 caracteres (RF02)."""
    return "usr" + "".join(
        LETRAS[(indice // 26**posicao) % 26] for posicao in range(3)
    )


def _estudante_de_apoio(indice: int, hash_senha: str) -> Estudante:
    estudante = Estudante(
        DadosBasicosUsuario(
            nome=f"Usuario {indice}",
            login=_login_de_apoio(indice),
            email=f"u{indice}@ci.ufpb.br",
            senha=hash_senha,
            telefone=f"839{indice:08d}",
        ),
        matricula=f"{3000000 + indice}",
    )
    estudante.id = indice + 1
    return estudante


def popular(repositorio, quantidade: int = QUANTIDADE) -> None:
    """Coloca `quantidade` estudantes no repositorio sem gravar a cada um."""
    hash_senha = gerar_hash_senha("Apoio#2026")
    repositorio._usuarios.extend(
        _estudante_de_apoio(indice, hash_senha) for indice in range(quantidade)
    )
    repositorio._proximo_id = quantidade + 1


def _montar_fachada(repositorio_usuarios) -> FacadeSingletonController:
    return FacadeSingletonController.obter_instancia(
        repositorio_usuarios,
        RepositorioRestaurantesMemoria(),
        RepositorioAcessosMemoria(),
        criar_adaptador_logging(),
    )


def medir(operacao):
    """Devolve (resultado, duracao em segundos) medidos com perf_counter."""
    inicio = time.perf_counter()
    resultado = operacao()
    return resultado, time.perf_counter() - inicio


def exigir_ate(duracao: float, limite: float, descricao: str) -> None:
    assert duracao <= limite, (
        f"{descricao} levou {duracao * 1000:.1f} ms, "
        f"acima do limite de {limite * 1000:.0f} ms"
    )


@pytest.fixture(autouse=True)
def fachada_limpa():
    FacadeSingletonController.reiniciar()
    yield
    FacadeSingletonController.reiniciar()


@pytest.fixture
def repositorio_memoria_populado():
    repositorio = RepositorioUsuariosMemoria()
    popular(repositorio)
    return repositorio


@pytest.fixture
def arquivo_populado(tmp_path):
    caminho = tmp_path / "usuarios.bin"
    repositorio = RepositorioUsuariosArquivo(caminho)
    popular(repositorio)
    repositorio._salvar()
    return caminho


# --- NF-DES-01: Tempo de cadastro -----------------------------------------


def test_cadastro_com_10000_usuarios_em_memoria_ate_1s(repositorio_memoria_populado):
    fachada = _montar_fachada(repositorio_memoria_populado)
    assert fachada.contar_usuarios() == QUANTIDADE

    usuario, duracao = medir(lambda: fachada.cadastrar_usuario(NOVO_USUARIO))

    assert usuario.id == QUANTIDADE + 1
    exigir_ate(duracao, LIMITE_CADASTRO, "cadastro com 10.000 usuarios em memoria")


def test_cadastro_com_10000_usuarios_em_arquivo_ate_1s(arquivo_populado):
    fachada = _montar_fachada(RepositorioUsuariosArquivo(arquivo_populado))
    assert fachada.contar_usuarios() == QUANTIDADE

    usuario, duracao = medir(lambda: fachada.cadastrar_usuario(NOVO_USUARIO))

    assert usuario.id == QUANTIDADE + 1
    exigir_ate(duracao, LIMITE_CADASTRO, "cadastro com 10.000 usuarios em arquivo")


# --- NF-DES-02: Tempo de listagem e de carga ------------------------------


def test_listagem_de_10000_usuarios_ate_100ms(repositorio_memoria_populado):
    fachada = _montar_fachada(repositorio_memoria_populado)

    usuarios, duracao = medir(fachada.listar_usuarios)

    assert len(usuarios) == QUANTIDADE
    exigir_ate(duracao, LIMITE_LISTAGEM, "listagem de 10.000 usuarios")


def test_carga_de_arquivo_com_10000_usuarios_ate_1s(arquivo_populado):
    repositorio, duracao = medir(lambda: RepositorioUsuariosArquivo(arquivo_populado))

    assert repositorio.contar() == QUANTIDADE
    exigir_ate(duracao, LIMITE_CARGA, "carga do arquivo com 10.000 usuarios")
