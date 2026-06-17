"""Equipamentos do parque de TI: base abstrata + tipos concretos.

Demonstra:
- Abstração: Equipamento é ABC com método abstrato ficha_tecnica().
- Herança: Computador/Notebook/Impressora herdam de Equipamento (e Notebook
  herda de Computador — herança em dois níveis).
- Polimorfismo: cada tipo implementa ficha_tecnica() à sua maneira; quem usa
  só chama equip.ficha_tecnica() sem saber o tipo concreto.
- Encapsulamento: _status é privado e só muda pelos métodos de transição;
  a leitura é exposta por uma @property somente-leitura.
"""
from abc import ABC, abstractmethod

from dominio.status import StatusEquipamento
from dominio.erros import TransicaoInvalida, DadoInvalido


class Equipamento(ABC):
    """Item de TI sob guarda de uma escola.

    O status nasce ATIVA e só muda pelos métodos enviar_manutencao() e
    retornar_operacao() — não há setter público (encapsulamento).
    """

    def __init__(self, patrimonio, marca, modelo, num_serie):
        if not patrimonio or not modelo:
            raise DadoInvalido("Patrimônio e modelo são obrigatórios.")
        self.patrimonio = patrimonio
        self.marca = marca
        self.modelo = modelo
        self.num_serie = num_serie
        self._status = StatusEquipamento.ATIVA  # atributo privado

    @property
    def status(self):
        """Leitura do status. Sem setter público: muda só pelas transições."""
        return self._status

    # --- transições de estado (regra de negócio) ---

    def enviar_manutencao(self):
        """ATIVA -> EM_MANUTENCAO. Erro se já não estiver ativa."""
        if self._status != StatusEquipamento.ATIVA:
            raise TransicaoInvalida(
                f"Equipamento {self.patrimonio} não está ativo "
                f"(está '{self._status.value}'); não pode ir para manutenção."
            )
        self._status = StatusEquipamento.EM_MANUTENCAO

    def retornar_operacao(self):
        """EM_MANUTENCAO -> ATIVA. Erro se não estiver em manutenção."""
        if self._status != StatusEquipamento.EM_MANUTENCAO:
            raise TransicaoInvalida(
                f"Equipamento {self.patrimonio} não está em manutenção "
                f"(está '{self._status.value}'); não pode voltar a operar."
            )
        self._status = StatusEquipamento.ATIVA

    @abstractmethod
    def ficha_tecnica(self) -> str:
        """Resumo legível do equipamento (cada tipo implementa o seu)."""
        ...

    @property
    def tipo(self) -> str:
        """Nome do tipo concreto, usado na serialização e nas contagens."""
        return type(self).__name__

    # --- serialização (usada pela camada de persistência) ---

    def to_dict(self):
        """Serializa campos comuns; subclasses estendem via _extra()."""
        d = {
            "tipo": self.tipo,
            "patrimonio": self.patrimonio,
            "marca": self.marca,
            "modelo": self.modelo,
            "num_serie": self.num_serie,
            "status": self._status.value,
        }
        d.update(self._extra())
        return d

    def _extra(self):
        """Campos específicos da subclasse. Default: nenhum."""
        return {}

    @staticmethod
    def from_dict(d):
        """Reconstrói o tipo concreto a partir da chave 'tipo' (polimorfismo)."""
        classes = {
            "Computador": Computador,
            "Notebook": Notebook,
            "Impressora": Impressora,
        }
        cls = classes[d["tipo"]]
        obj = cls._construir(d)
        obj._status = StatusEquipamento(d["status"])  # restaura o status salvo
        return obj


class Computador(Equipamento):
    """Desktop. Acrescenta specs de hardware."""

    def __init__(self, patrimonio, marca, modelo, num_serie,
                 processador, memoria_gb):
        super().__init__(patrimonio, marca, modelo, num_serie)
        self.processador = processador
        self.memoria_gb = memoria_gb

    def ficha_tecnica(self) -> str:
        return (f"Computador {self.marca} {self.modelo} | "
                f"{self.processador}, {self.memoria_gb}GB RAM | "
                f"patr. {self.patrimonio} | {self._status.value}")

    def _extra(self):
        return {"processador": self.processador, "memoria_gb": self.memoria_gb}

    @staticmethod
    def _construir(d):
        return Computador(d["patrimonio"], d["marca"], d["modelo"],
                          d["num_serie"], d["processador"], d["memoria_gb"])


class Notebook(Computador):
    """Notebook: é um computador com tela (herança em dois níveis)."""

    def __init__(self, patrimonio, marca, modelo, num_serie,
                 processador, memoria_gb, polegadas):
        super().__init__(patrimonio, marca, modelo, num_serie,
                         processador, memoria_gb)
        self.polegadas = polegadas

    def ficha_tecnica(self) -> str:
        return (f'Notebook {self.marca} {self.modelo} {self.polegadas}" | '
                f"{self.processador}, {self.memoria_gb}GB RAM | "
                f"patr. {self.patrimonio} | {self._status.value}")

    def _extra(self):
        return {"processador": self.processador, "memoria_gb": self.memoria_gb,
                "polegadas": self.polegadas}

    @staticmethod
    def _construir(d):
        return Notebook(d["patrimonio"], d["marca"], d["modelo"], d["num_serie"],
                        d["processador"], d["memoria_gb"], d["polegadas"])


class Impressora(Equipamento):
    """Impressora. Acrescenta informação de toner."""

    def __init__(self, patrimonio, marca, modelo, num_serie,
                 colorida, modelo_toner):
        super().__init__(patrimonio, marca, modelo, num_serie)
        self.colorida = colorida
        self.modelo_toner = modelo_toner

    def ficha_tecnica(self) -> str:
        cor = "colorida" if self.colorida else "mono"
        return (f"Impressora {self.marca} {self.modelo} ({cor}) | "
                f"toner {self.modelo_toner} | "
                f"patr. {self.patrimonio} | {self._status.value}")

    def _extra(self):
        return {"colorida": self.colorida, "modelo_toner": self.modelo_toner}

    @staticmethod
    def _construir(d):
        return Impressora(d["patrimonio"], d["marca"], d["modelo"],
                          d["num_serie"], d["colorida"], d["modelo_toner"])
