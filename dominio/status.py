"""Estados válidos das entidades do domínio.

Usar Enum em vez de strings soltas evita erro de digitação ("ativa" vs "Ativa")
e deixa explícito quais são os únicos estados possíveis de cada entidade.
"""
from enum import Enum


class StatusEquipamento(Enum):
    """Situação de um equipamento no parque de TI."""
    ATIVA = "ativa"
    EM_MANUTENCAO = "em manutenção"
    BAIXADA = "baixada"


class StatusOS(Enum):
    """Situação de uma ordem de serviço."""
    ABERTA = "aberta"
    CONCLUIDA = "concluída"
