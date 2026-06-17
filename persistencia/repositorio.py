"""Camada de persistência: lê/grava o domínio em JSON.

Fica separada do domínio de propósito: as classes de dominio/ não sabem que
existe arquivo. Trocar JSON por banco de dados no futuro mexe só aqui.
"""
import json
import os

from dominio.escola import Escola
from dominio.ordem_servico import OrdemServico


class RepositorioJSON:
    """Guarda escolas e ordens de serviço num arquivo JSON."""

    def __init__(self, caminho="dados.json"):
        self.caminho = caminho

    def salvar(self, escolas, ordens):
        dados = {
            "escolas": [e.to_dict() for e in escolas],
            "ordens": [o.to_dict() for o in ordens],
        }
        with open(self.caminho, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)

    def carregar(self):
        """Retorna (escolas, ordens). Se não houver arquivo, gera o seed."""
        if not os.path.exists(self.caminho):
            escolas, ordens = self._seed()
            self.salvar(escolas, ordens)
            return escolas, ordens
        with open(self.caminho, encoding="utf-8") as f:
            dados = json.load(f)
        escolas = [Escola.from_dict(e) for e in dados["escolas"]]
        # índice patrimônio -> equipamento, para religar as OS aos objetos
        indice = {eq.patrimonio: eq
                  for esc in escolas for eq in esc.equipamentos}
        ordens = [OrdemServico.from_dict(o, indice)
                  for o in dados.get("ordens", [])]
        return escolas, ordens

    def _seed(self):
        """Dados de exemplo pré-carregados, para abrir já com conteúdo."""
        from dominio.equipamento import Computador, Notebook, Impressora
        e1 = Escola("EM Jorge Amado", "Centro", "(61) 3000-1000")
        e1.adicionar_equipamento(
            Computador("PC-001", "Dell", "OptiPlex 3080", "SN-A1", "i5", 8))
        e1.adicionar_equipamento(
            Impressora("IMP-001", "HP", "LaserJet M404", "SN-A2", False, "CF259A"))
        e2 = Escola("EM Emília Ferreiro", "Setor Norte", "(61) 3000-2000")
        e2.adicionar_equipamento(
            Notebook("NB-001", "Acer", "Aspire 5", "SN-B1", "i7", 16, 15.6))
        e2.adicionar_equipamento(
            Computador("PC-002", "Positivo", "Master", "SN-B2", "i3", 4))
        e2.adicionar_equipamento(
            Impressora("IMP-002", "Epson", "L3250", "SN-B3", True, "T544"))
        ordens = []
        return [e1, e2], ordens
