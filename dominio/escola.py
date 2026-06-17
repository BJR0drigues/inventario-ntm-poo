"""Escola: agrega (compõe) os equipamentos do seu parque de TI.

Demonstra composição: uma Escola "tem" vários Equipamentos. Os equipamentos
ficam numa lista privada e só são acessados por uma cópia defensiva, para
ninguém mexer na lista interna por fora.
"""
from collections import Counter

from dominio.erros import DadoInvalido


class Escola:
    """Uma escola municipal e a lista de equipamentos sob sua guarda."""

    def __init__(self, nome, regiao="", telefone=""):
        if not nome:
            raise DadoInvalido("Nome da escola é obrigatório.")
        self.nome = nome
        self.regiao = regiao
        self.telefone = telefone
        self._equipamentos = []  # composição

    @property
    def equipamentos(self):
        """Cópia defensiva da lista (não deixa alterarem a interna por fora)."""
        return list(self._equipamentos)

    def adicionar_equipamento(self, equip):
        self._equipamentos.append(equip)

    def remover_equipamento(self, patrimonio):
        self._equipamentos = [
            e for e in self._equipamentos if e.patrimonio != patrimonio
        ]

    def contagem_por_status(self):
        """dict StatusEquipamento -> quantidade (para o dashboard)."""
        return Counter(e.status for e in self._equipamentos)

    def contagem_por_tipo(self):
        """dict nome_do_tipo -> quantidade (para o dashboard)."""
        return Counter(e.tipo for e in self._equipamentos)

    # --- serialização ---

    def to_dict(self):
        return {
            "nome": self.nome,
            "regiao": self.regiao,
            "telefone": self.telefone,
            "equipamentos": [e.to_dict() for e in self._equipamentos],
        }

    @staticmethod
    def from_dict(d):
        from dominio.equipamento import Equipamento
        escola = Escola(d["nome"], d.get("regiao", ""), d.get("telefone", ""))
        for ed in d.get("equipamentos", []):
            escola.adicionar_equipamento(Equipamento.from_dict(ed))
        return escola
