from typing import List, Optional

from source.aplicacao.filtros import EstrategiaFiltro, filtrar
from source.aplicacao.eventos import (
    EventoRestaurante,
    PublicadorEventosRestaurante,
    TipoEventoRestaurante,
)
from source.aplicacao.restaurantes.excecoes import (
    DadosRestauranteInvalidos,
    RestauranteNaoEncontrado,
    RestauranteVinculado,
)
from source.aplicacao.restaurantes.validador_restaurante import (
    ValidadorRestaurante,
)
from source.dominio.restaurantes import (
    DadosRestaurante,
    Restaurante,
    RepositorioRestaurantes,
)
from source.dominio.usuarios import GestorRestaurante, RepositorioUsuarios


class ControladorRestaurante:
    def __init__(
        self,
        repositorio: RepositorioRestaurantes,
        validador: ValidadorRestaurante,
        repositorio_usuarios: RepositorioUsuarios,
    ) -> None:
        self.repositorio = repositorio
        self.validador = validador
        self.repositorio_usuarios = repositorio_usuarios
        # Subject do Observer: avisa os inscritos depois de cada mudanca gravada.
        self.eventos = PublicadorEventosRestaurante()

    def cadastrar(self, dados: DadosRestaurante) -> Restaurante:
        dados_validos = self._validar_e_normalizar(dados)
        restaurante = Restaurante(dados_validos)
        return self.repositorio.adicionar(restaurante)

    def buscar_por_id(self, restaurante_id: int) -> Restaurante:
        restaurante = self.repositorio.buscar_por_id(restaurante_id)
        if restaurante is None:
            raise RestauranteNaoEncontrado(restaurante_id)
        return restaurante

    def listar_todos(
        self, filtro: Optional[EstrategiaFiltro] = None
    ) -> List[Restaurante]:
        return filtrar(self.repositorio.listar_todos(), filtro)

    def contar(self) -> int:
        return self.repositorio.contar()

    def atualizar(
        self,
        restaurante_id: int,
        dados: DadosRestaurante,
    ) -> Restaurante:
        restaurante = self.buscar_por_id(restaurante_id)
        dados_validos = self._validar_e_normalizar(dados)
        restaurante.atualizar_dados(dados_validos)
        atualizado = self.repositorio.atualizar(restaurante)
        self._publicar(TipoEventoRestaurante.ATUALIZADO, atualizado)
        return atualizado

    def ativar(self, restaurante_id: int) -> Restaurante:
        restaurante = self.buscar_por_id(restaurante_id)
        restaurante.ativar()
        ativado = self.repositorio.atualizar(restaurante)
        self._publicar(TipoEventoRestaurante.ATIVADO, ativado)
        return ativado

    def desativar(self, restaurante_id: int) -> Restaurante:
        restaurante = self.buscar_por_id(restaurante_id)
        restaurante.desativar()
        desativado = self.repositorio.atualizar(restaurante)
        self._publicar(TipoEventoRestaurante.DESATIVADO, desativado)
        return desativado

    def regravar(self, restaurante: Restaurante) -> Restaurante:
        """Persiste um restaurante cujo estado foi restaurado (desfazimento).

        Nao valida os dados: o estado restaurado ja foi aceito antes.
        """
        regravado = self.repositorio.atualizar(restaurante)
        self._publicar(TipoEventoRestaurante.ATUALIZACAO_DESFEITA, regravado)
        return regravado

    def remover(self, restaurante_id: int) -> bool:
        restaurante = self.repositorio.buscar_por_id(restaurante_id)
        if restaurante is None:
            return False

        gestores_vinculados = any(
            isinstance(usuario, GestorRestaurante)
            and usuario.restaurante_id == restaurante_id
            for usuario in self.repositorio_usuarios.listar_todos()
        )
        if gestores_vinculados:
            raise RestauranteVinculado(restaurante_id)

        removido = self.repositorio.remover(restaurante_id)
        if removido:
            self._publicar(TipoEventoRestaurante.REMOVIDO, restaurante)
        return removido

    def _publicar(
        self, tipo: TipoEventoRestaurante, restaurante: Restaurante
    ) -> None:
        self.eventos.publicar(
            EventoRestaurante(tipo, restaurante.id, restaurante.nome)
        )

    def _validar_e_normalizar(self, dados: DadosRestaurante) -> DadosRestaurante:
        erros = self.validador.validar(dados)
        if erros:
            raise DadosRestauranteInvalidos(erros)

        return DadosRestaurante(
            nome=dados.nome.strip(),
            descricao=dados.descricao.strip(),
            localizacao=dados.localizacao.strip(),
            telefone=dados.telefone.strip(),
            horario_limite_agendamento=dados.horario_limite_agendamento,
        )
