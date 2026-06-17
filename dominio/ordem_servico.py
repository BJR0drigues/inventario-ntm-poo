"""Ordem de Serviço: máquina de estados de um atendimento técnico.

Regra de negócio central (a mesma do sistema real em Django):
- abrir uma OS coloca o equipamento em manutenção automaticamente;
- concluir a OS devolve o equipamento para operação.
A OS nunca é apagada — o histórico de atendimentos é permanente.
"""
from datetime import datetime

from dominio.status import StatusOS
from dominio.erros import TransicaoInvalida, DadoInvalido


class OrdemServico:
    """Atendimento a um equipamento. Mantém referência ao equipamento
    (associação) e coordena a mudança de status dele."""

    def __init__(self, equipamento, descricao_problema):
        if not descricao_problema:
            raise DadoInvalido("Descrição do problema é obrigatória.")
        self.equipamento = equipamento          # associação
        self.descricao_problema = descricao_problema
        self.solucao = ""
        self.aberta_em = datetime.now()
        self.fechada_em = None
        self._status = StatusOS.ABERTA
        # regra de negócio: abrir OS tira o equipamento de operação.
        # Se o equipamento já estiver em manutenção, enviar_manutencao()
        # levanta TransicaoInvalida e a OS não chega a ser criada.
        equipamento.enviar_manutencao()

    @property
    def status(self):
        return self._status

    def concluir(self, solucao):
        """ABERTA -> CONCLUIDA. Devolve o equipamento para operação.

        Valida o estado da OS ANTES de mexer no equipamento: assim uma
        segunda chamada de concluir() falha cedo e não bagunça o status
        do equipamento.
        """
        if self._status != StatusOS.ABERTA:
            raise TransicaoInvalida(
                "Esta ordem de serviço já foi concluída."
            )
        self.solucao = solucao
        self.fechada_em = datetime.now()
        self._status = StatusOS.CONCLUIDA
        self.equipamento.retornar_operacao()

    # --- serialização (a OS referencia o equipamento pelo patrimônio) ---

    def to_dict(self):
        return {
            "patrimonio": self.equipamento.patrimonio,
            "descricao_problema": self.descricao_problema,
            "solucao": self.solucao,
            "status": self._status.value,
            "aberta_em": self.aberta_em.isoformat(),
            "fechada_em": self.fechada_em.isoformat() if self.fechada_em else None,
        }

    @staticmethod
    def from_dict(d, equipamentos_por_patrimonio):
        """Recria a OS já ligada ao objeto equipamento.

        Usa __new__ para pular o __init__ — senão recriar uma OS aberta
        chamaria enviar_manutencao() de novo num equipamento que já está
        com o status correto restaurado pela persistência.
        """
        equip = equipamentos_por_patrimonio[d["patrimonio"]]
        os_ = OrdemServico.__new__(OrdemServico)
        os_.equipamento = equip
        os_.descricao_problema = d["descricao_problema"]
        os_.solucao = d.get("solucao", "")
        os_._status = StatusOS(d["status"])
        os_.aberta_em = datetime.fromisoformat(d["aberta_em"])
        os_.fechada_em = (datetime.fromisoformat(d["fechada_em"])
                          if d.get("fechada_em") else None)
        return os_
