from datetime import datetime, time
from typing import Any, Dict, Optional

from source.dominio.memento import OriginadorMemento
from source.dominio.restaurantes.dados_restaurante import DadosRestaurante
from source.dominio.restaurantes.estado_restaurante import (
    EstadoAtivo,
    EstadoRestaurante,
    StatusRestaurante,
    estado_para,
)
from source.dominio.restaurantes.memento import RestauranteMemento


class Restaurante(OriginadorMemento):
    _classe_memento = RestauranteMemento

    def __init__(self, dados: DadosRestaurante) -> None:
        self.id: Optional[int] = None
        self.nome: str
        self.descricao: str
        self.localizacao: str
        self.telefone: str
        self.horario_limite_agendamento: time
        self.data_cadastro: datetime
        self._aplicar_dados(dados)
        self._estado: EstadoRestaurante = EstadoAtivo()
        self.data_cadastro = datetime.now()

    @property
    def status(self) -> StatusRestaurante:
        return self._estado.status

    def ativar(self) -> None:
        self._estado.ativar(self)

    def desativar(self) -> None:
        self._estado.desativar(self)

    def aceita_gestor(self) -> bool:
        return self._estado.aceita_gestor()

    def _mudar_estado(self, estado: EstadoRestaurante) -> None:
        self._estado = estado

    def restaurar_memento(self, memento) -> None:
        """Restaura os dados cadastrais, preservando o status atual.

        O status so muda por transicoes do State; desfazer uma atualizacao de
        dados (RF19) nao reverte uma ativacao ou desativacao posterior.
        """
        estado_atual = self._estado
        super().restaurar_memento(memento)
        self._estado = estado_atual

    def __setstate__(self, estado: Dict[str, Any]) -> None:
        # Arquivos gravados antes do State guardavam o enum em "status".
        if "_estado" not in estado and "status" in estado:
            estado = dict(estado)
            estado["_estado"] = estado_para(estado.pop("status"))
        self.__dict__.update(estado)

    def atualizar_dados(self, dados: DadosRestaurante) -> None:
        self._aplicar_dados(dados)

    def _aplicar_dados(self, dados: DadosRestaurante) -> None:
        self.nome = dados.nome
        self.descricao = dados.descricao
        self.localizacao = dados.localizacao
        self.telefone = dados.telefone
        self.horario_limite_agendamento = dados.horario_limite_agendamento
