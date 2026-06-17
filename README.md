# Inventário NTM — versão POO

Aplicação desktop (CustomTkinter) que mapeia equipamentos de TI das escolas
municipais e registra ordens de serviço. Reaproveita o domínio de um sistema
real (o Parque de TI do NTM da Secretaria Municipal de Educação de
Planaltina-GO) numa modelagem 100% Orientada a Objetos.

## O que o programa faz

- Cadastra **escolas** e os **equipamentos** de TI de cada uma (computadores,
  notebooks e impressoras).
- Abre e conclui **Ordens de Serviço (OS)** para os equipamentos.
- Ao abrir uma OS, o equipamento vai automaticamente para *em manutenção*;
  ao concluir, volta para *ativa*.
- Mostra um **dashboard** com contagens por tipo e por status e a fila de OS
  abertas.
- Salva tudo em `dados.json` e abre já com dados de exemplo na primeira execução.

## Como executar

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
```

Rodar os testes:

```bash
.venv/bin/python -m unittest discover tests -v
```

## Conceitos de POO aplicados

| Conceito | Onde |
|---|---|
| **Abstração** | `Equipamento(ABC)` com `@abstractmethod ficha_tecnica()` (`dominio/equipamento.py`) |
| **Herança** | `Computador`, `Notebook`, `Impressora` herdam de `Equipamento`; `Notebook` herda de `Computador` (herança em dois níveis) |
| **Polimorfismo** | a GUI e a persistência chamam `equip.ficha_tecnica()` / `equip.to_dict()` sem conhecer o tipo concreto |
| **Encapsulamento** | `_status` privado; muda só por `enviar_manutencao()`/`retornar_operacao()`; leitura por `@property status` sem setter |
| **Composição** | `Escola` contém seus `Equipamento`s (lista privada + cópia defensiva); `OrdemServico` referencia um equipamento |

## Regra de negócio

Abrir uma OS coloca o equipamento em manutenção automaticamente; concluir
devolve para operação. Transições inválidas (abrir OS de equipamento já em
manutenção, concluir OS duas vezes) levantam exceções próprias definidas em
`dominio/erros.py`, tratadas pela GUI em caixas de mensagem.

## Estrutura do projeto

```
inventario_ntm_poo/
├── dominio/        # classes de POO pura (sem GUI, sem arquivo)
│   ├── status.py        # Enums de estado
│   ├── erros.py         # exceções próprias
│   ├── equipamento.py   # Equipamento (ABC) + Computador/Notebook/Impressora
│   ├── escola.py        # Escola (composição)
│   └── ordem_servico.py # OrdemServico (máquina de estados)
├── persistencia/   # leitura/escrita em JSON + seed
├── gui/            # interface CustomTkinter (4 abas)
├── tests/          # testes de unidade do domínio (unittest)
└── main.py         # ponto de entrada
```

As camadas são isoladas de propósito: o domínio não conhece a GUI nem o
arquivo; a GUI e a persistência apenas usam o domínio. Isso é o que permite
testar as regras de negócio sem abrir nenhuma janela.
