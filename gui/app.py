"""Janela principal (CustomTkinter).

A GUI é só uma casca: ela lê do usuário, chama métodos do domínio e do
repositório, e mostra o resultado. Toda regra de negócio vive em dominio/.
Erros de regra (ErroDominio) viram messagebox — a interface nunca quebra.
"""
import customtkinter as ctk
from tkinter import messagebox

from persistencia.repositorio import RepositorioJSON
from dominio.equipamento import Computador, Notebook, Impressora
from dominio.escola import Escola
from dominio.ordem_servico import OrdemServico
from dominio.status import StatusOS
from dominio.erros import ErroDominio


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Inventário NTM — Parque de TI")
        self.geometry("900x600")
        ctk.set_appearance_mode("dark")

        self.repo = RepositorioJSON()
        self.escolas, self.ordens = self.repo.carregar()

        self.abas = ctk.CTkTabview(self)
        self.abas.pack(fill="both", expand=True, padx=10, pady=10)
        for nome in ("Dashboard", "Escolas", "Equipamentos", "Ordens de Serviço"):
            self.abas.add(nome)

        self._montar_dashboard()
        self._montar_escolas()
        self._montar_equipamentos()
        self._montar_ordens()

    # ---- utilidades ----
    def _salvar(self):
        self.repo.salvar(self.escolas, self.ordens)

    def _equipamentos_flat(self):
        return [(esc, eq) for esc in self.escolas for eq in esc.equipamentos]

    def _refresh(self):
        """Redesenha as abas que dependem dos dados após uma mudança."""
        for nome in ("Dashboard", "Equipamentos", "Ordens de Serviço"):
            for w in self.abas.tab(nome).winfo_children():
                w.destroy()
        self._montar_dashboard()
        self._montar_equipamentos()
        self._montar_ordens()

    # ---- Dashboard ----
    def _montar_dashboard(self):
        aba = self.abas.tab("Dashboard")
        total = sum(len(e.equipamentos) for e in self.escolas)
        ctk.CTkLabel(aba, text=f"Total de equipamentos: {total}",
                     font=("", 18, "bold")).pack(anchor="w", padx=20, pady=10)
        for esc in self.escolas:
            tipos = esc.contagem_por_tipo()
            status = esc.contagem_por_status()
            resumo = (f"{esc.nome} — "
                      + ", ".join(f"{k}:{v}" for k, v in tipos.items())
                      + " | "
                      + ", ".join(f"{k.value}:{v}" for k, v in status.items()))
            ctk.CTkLabel(aba, text=resumo).pack(anchor="w", padx=30)
        abertas = [o for o in self.ordens if o.status == StatusOS.ABERTA]
        ctk.CTkLabel(aba, text=f"\nOS abertas: {len(abertas)}",
                     font=("", 14, "bold")).pack(anchor="w", padx=20)
        for o in abertas:
            ctk.CTkLabel(
                aba, text=f"  • {o.equipamento.patrimonio}: {o.descricao_problema}"
            ).pack(anchor="w", padx=30)

    # ---- Escolas ----
    def _montar_escolas(self):
        aba = self.abas.tab("Escolas")
        nome = ctk.CTkEntry(aba, placeholder_text="Nome da escola")
        regiao = ctk.CTkEntry(aba, placeholder_text="Região")
        tel = ctk.CTkEntry(aba, placeholder_text="Telefone")
        for w in (nome, regiao, tel):
            w.pack(fill="x", padx=20, pady=4)

        def add():
            try:
                self.escolas.append(Escola(nome.get(), regiao.get(), tel.get()))
                self._salvar()
                nome.delete(0, "end")
                regiao.delete(0, "end")
                tel.delete(0, "end")
                self.lista_escolas()
                self._refresh()
            except ErroDominio as e:
                messagebox.showerror("Erro", str(e))

        ctk.CTkButton(aba, text="Adicionar escola", command=add).pack(pady=6)
        self._lista_esc_frame = ctk.CTkScrollableFrame(aba, height=300)
        self._lista_esc_frame.pack(fill="both", expand=True, padx=20, pady=10)
        self.lista_escolas()

    def lista_escolas(self):
        for w in self._lista_esc_frame.winfo_children():
            w.destroy()
        for esc in self.escolas:
            ctk.CTkLabel(
                self._lista_esc_frame,
                text=f"{esc.nome} ({esc.regiao}) — {len(esc.equipamentos)} equip."
            ).pack(anchor="w")

    # ---- Equipamentos ----
    def _montar_equipamentos(self):
        aba = self.abas.tab("Equipamentos")
        if not self.escolas:
            ctk.CTkLabel(aba, text="Cadastre uma escola primeiro.").pack(pady=20)
            return
        nomes = [e.nome for e in self.escolas]
        sel_escola = ctk.CTkOptionMenu(aba, values=nomes)
        sel_escola.pack(padx=20, pady=4)
        sel_tipo = ctk.CTkOptionMenu(
            aba, values=["Computador", "Notebook", "Impressora"],
            command=lambda _=None: montar_campos())
        sel_tipo.pack(padx=20, pady=4)

        # campos comuns. Patrimônio e nº de série são digitados (únicos por item).
        # Marca e modelo são CTkComboBox: dá pra escolher na lista OU digitar
        # um valor novo que não esteja entre as sugestões.
        patr = ctk.CTkEntry(aba, placeholder_text="Patrimônio")
        patr.pack(fill="x", padx=20, pady=2)
        marca = ctk.CTkComboBox(
            aba, values=["Dell", "HP", "Acer", "Lenovo", "Positivo", "Epson"])
        marca.set("")  # começa vazio, não na 1ª sugestão
        marca.pack(fill="x", padx=20, pady=2)
        modelo = ctk.CTkComboBox(
            aba, values=["OptiPlex 3080", "Aspire 5", "Master",
                         "LaserJet M404", "L3250"])
        modelo.set("")
        modelo.pack(fill="x", padx=20, pady=2)
        serie = ctk.CTkEntry(aba, placeholder_text="Nº de série")
        serie.pack(fill="x", padx=20, pady=2)

        # área de campos que MUDA conforme o tipo selecionado
        area_extra = ctk.CTkFrame(aba, fg_color="transparent")
        area_extra.pack(fill="x", padx=20, pady=2)
        campos = {}  # nome_do_campo -> widget

        def montar_campos():
            """Recria os campos específicos do tipo escolhido."""
            for w in area_extra.winfo_children():
                w.destroy()
            campos.clear()
            tipo = sel_tipo.get()
            # processador, memória, polegadas e toner também são listas
            # com sugestões, mas continuam digitáveis (CTkComboBox).
            if tipo in ("Computador", "Notebook"):
                campos["processador"] = ctk.CTkComboBox(
                    area_extra,
                    values=["i3", "i5", "i7", "Ryzen 3", "Ryzen 5", "Celeron"])
                campos["processador"].set("")
                campos["memoria_gb"] = ctk.CTkComboBox(
                    area_extra, values=["4", "8", "16", "32"])
                campos["memoria_gb"].set("")
            if tipo == "Notebook":
                campos["polegadas"] = ctk.CTkComboBox(
                    area_extra, values=["13.3", "14", "15.6", "17"])
                campos["polegadas"].set("")
            if tipo == "Impressora":
                campos["colorida"] = ctk.CTkCheckBox(
                    area_extra, text="Colorida")
                campos["modelo_toner"] = ctk.CTkComboBox(
                    area_extra, values=["CF259A", "T544", "TN-1060", "664"])
                campos["modelo_toner"].set("")
            for w in campos.values():
                w.pack(fill="x", pady=2)

        montar_campos()  # desenha os campos do tipo inicial

        def add():
            try:
                escola = self.escolas[nomes.index(sel_escola.get())]
                tipo = sel_tipo.get()
                if tipo == "Computador":
                    eq = Computador(
                        patr.get(), marca.get(), modelo.get(), serie.get(),
                        campos["processador"].get(),
                        int(campos["memoria_gb"].get()))
                elif tipo == "Notebook":
                    eq = Notebook(
                        patr.get(), marca.get(), modelo.get(), serie.get(),
                        campos["processador"].get(),
                        int(campos["memoria_gb"].get()),
                        float(campos["polegadas"].get()))
                else:
                    eq = Impressora(
                        patr.get(), marca.get(), modelo.get(), serie.get(),
                        bool(campos["colorida"].get()),
                        campos["modelo_toner"].get())
                escola.adicionar_equipamento(eq)
                self._salvar()
                self._refresh()
            except (ErroDominio, ValueError) as e:
                messagebox.showerror(
                    "Erro", f"Confira os campos: {e}")

        ctk.CTkButton(aba, text="Adicionar equipamento", command=add).pack(pady=6)
        frame = ctk.CTkScrollableFrame(aba, height=250)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        for esc, eq in self._equipamentos_flat():
            ctk.CTkLabel(
                frame, text=f"[{esc.nome}] {eq.ficha_tecnica()}"
            ).pack(anchor="w")

    # ---- Ordens de Serviço ----
    def _montar_ordens(self):
        aba = self.abas.tab("Ordens de Serviço")
        flat = self._equipamentos_flat()
        rotulos = [f"{eq.patrimonio} ({esc.nome})" for esc, eq in flat]
        if rotulos:
            sel = ctk.CTkOptionMenu(aba, values=rotulos)
            sel.pack(padx=20, pady=4)
            desc = ctk.CTkEntry(aba, placeholder_text="Descrição do problema")
            desc.pack(fill="x", padx=20, pady=4)

            def abrir():
                try:
                    _, eq = flat[rotulos.index(sel.get())]
                    self.ordens.append(OrdemServico(eq, desc.get()))
                    self._salvar()
                    self._refresh()
                except ErroDominio as e:
                    messagebox.showerror("Erro", str(e))

            ctk.CTkButton(aba, text="Abrir OS", command=abrir).pack(pady=6)

        frame = ctk.CTkScrollableFrame(aba, height=300)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        for o in self.ordens:
            linha = ctk.CTkFrame(frame)
            linha.pack(fill="x", pady=2)
            ctk.CTkLabel(
                linha,
                text=f"{o.equipamento.patrimonio} — {o.descricao_problema} "
                     f"[{o.status.value}]"
            ).pack(side="left", padx=4)
            if o.status == StatusOS.ABERTA:
                def concluir(ordem=o):
                    try:
                        ordem.concluir("Resolvido")
                        self._salvar()
                        self._refresh()
                    except ErroDominio as e:
                        messagebox.showerror("Erro", str(e))
                ctk.CTkButton(linha, text="Concluir", width=80,
                              command=concluir).pack(side="right", padx=4)
