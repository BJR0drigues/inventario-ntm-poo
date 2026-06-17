"""Testes de unidade do domínio (bônus da avaliação).

Cobrem as regras que não podem quebrar: encapsulamento do status, transições
de estado da OS e do equipamento, polimorfismo da ficha técnica, contagens da
escola e o round-trip de persistência.
"""
import os
import tempfile
import unittest

from dominio.equipamento import Computador, Notebook, Impressora
from dominio.escola import Escola
from dominio.ordem_servico import OrdemServico
from dominio.status import StatusEquipamento, StatusOS
from dominio.erros import TransicaoInvalida
from persistencia.repositorio import RepositorioJSON


class TestEquipamento(unittest.TestCase):
    def setUp(self):
        self.pc = Computador("PAT-001", "Dell", "OptiPlex", "SN1",
                              processador="i5", memoria_gb=8)

    def test_nasce_ativa(self):
        self.assertEqual(self.pc.status, StatusEquipamento.ATIVA)

    def test_status_nao_tem_setter_publico(self):
        # status é somente leitura: muda só pelos métodos de transição
        with self.assertRaises(AttributeError):
            self.pc.status = StatusEquipamento.BAIXADA

    def test_enviar_e_retornar_manutencao(self):
        self.pc.enviar_manutencao()
        self.assertEqual(self.pc.status, StatusEquipamento.EM_MANUTENCAO)
        self.pc.retornar_operacao()
        self.assertEqual(self.pc.status, StatusEquipamento.ATIVA)

    def test_manutencao_duplicada_falha(self):
        self.pc.enviar_manutencao()
        with self.assertRaises(TransicaoInvalida):
            self.pc.enviar_manutencao()

    def test_ficha_tecnica_polimorfica(self):
        imp = Impressora("PAT-002", "HP", "M404", "SN2",
                         colorida=False, modelo_toner="CF259A")
        self.assertIn("i5", self.pc.ficha_tecnica())
        self.assertIn("CF259A", imp.ficha_tecnica())


class TestEscola(unittest.TestCase):
    def setUp(self):
        self.escola = Escola("EM Jorge Amado", "Centro", "(61) 3000-0000")
        self.escola.adicionar_equipamento(
            Computador("P1", "Dell", "OptiPlex", "S1", "i5", 8))
        self.escola.adicionar_equipamento(
            Impressora("P2", "HP", "M404", "S2", False, "CF259A"))

    def test_compoe_equipamentos(self):
        self.assertEqual(len(self.escola.equipamentos), 2)

    def test_contagem_por_status(self):
        self.escola.equipamentos[0].enviar_manutencao()
        contagem = self.escola.contagem_por_status()
        self.assertEqual(contagem[StatusEquipamento.EM_MANUTENCAO], 1)
        self.assertEqual(contagem[StatusEquipamento.ATIVA], 1)

    def test_contagem_por_tipo(self):
        contagem = self.escola.contagem_por_tipo()
        self.assertEqual(contagem["Computador"], 1)
        self.assertEqual(contagem["Impressora"], 1)


class TestOrdemServico(unittest.TestCase):
    def setUp(self):
        self.pc = Computador("P1", "Dell", "OptiPlex", "S1", "i5", 8)

    def test_abrir_os_manda_equip_para_manutencao(self):
        os_ = OrdemServico(self.pc, "Não liga")
        self.assertEqual(self.pc.status, StatusEquipamento.EM_MANUTENCAO)
        self.assertEqual(os_.status, StatusOS.ABERTA)

    def test_concluir_os_devolve_equip_para_ativa(self):
        os_ = OrdemServico(self.pc, "Não liga")
        os_.concluir("Troca da fonte")
        self.assertEqual(self.pc.status, StatusEquipamento.ATIVA)
        self.assertEqual(os_.status, StatusOS.CONCLUIDA)
        self.assertEqual(os_.solucao, "Troca da fonte")

    def test_concluir_duas_vezes_falha(self):
        os_ = OrdemServico(self.pc, "Não liga")
        os_.concluir("ok")
        with self.assertRaises(TransicaoInvalida):
            os_.concluir("de novo")

    def test_abrir_os_de_equip_em_manutencao_falha(self):
        OrdemServico(self.pc, "Primeiro problema")
        with self.assertRaises(TransicaoInvalida):
            OrdemServico(self.pc, "Segundo problema ao mesmo tempo")


class TestPersistencia(unittest.TestCase):
    def test_salvar_e_carregar_preserva_dados(self):
        escola = Escola("EM Teste", "Centro", "x")
        escola.adicionar_equipamento(
            Notebook("P9", "Acer", "Aspire", "S9", "i7", 16, 15.6))
        caminho = os.path.join(tempfile.gettempdir(), "_t_inv.json")
        repo = RepositorioJSON(caminho)
        repo.salvar([escola], [])
        escolas, _ = repo.carregar()
        self.assertEqual(escolas[0].nome, "EM Teste")
        # o tipo concreto sobrevive ao round-trip (despacho polimórfico)
        self.assertIsInstance(escolas[0].equipamentos[0], Notebook)
        os.remove(caminho)

    def test_os_sobrevive_round_trip(self):
        escola = Escola("EM Teste", "Centro", "x")
        pc = Computador("P1", "Dell", "OptiPlex", "S1", "i5", 8)
        escola.adicionar_equipamento(pc)
        os_aberta = OrdemServico(pc, "Não liga")  # pc vai para manutenção
        caminho = os.path.join(tempfile.gettempdir(), "_t_inv_os.json")
        repo = RepositorioJSON(caminho)
        repo.salvar([escola], [os_aberta])
        escolas, ordens = repo.carregar()
        equip = escolas[0].equipamentos[0]
        self.assertEqual(equip.status, StatusEquipamento.EM_MANUTENCAO)
        self.assertEqual(ordens[0].status, StatusOS.ABERTA)
        # a OS recarregada aponta para o MESMO objeto equipamento da escola
        self.assertIs(ordens[0].equipamento, equip)
        os.remove(caminho)


if __name__ == "__main__":
    unittest.main()
