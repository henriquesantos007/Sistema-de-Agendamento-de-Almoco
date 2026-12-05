from source.dominio.excecoes import ErroPersistenciaBase


class ErroPersistencia(ErroPersistenciaBase):
    """Falha ao carregar ou persistir restaurantes."""


class TransicaoStatusInvalida(ValueError):
    """Mudanca de status nao permitida pelo estado atual do restaurante."""
