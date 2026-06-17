"""Exceções próprias do domínio (tratamento de erros — bônus da avaliação).

Ter uma hierarquia de exceções próprias deixa a GUI capturar só os erros de
regra de negócio (ErroDominio) sem engolir bugs de verdade do Python.
"""


class ErroDominio(Exception):
    """Base de todos os erros de regra de negócio."""


class TransicaoInvalida(ErroDominio):
    """Tentativa de mudar um estado de forma não permitida."""


class DadoInvalido(ErroDominio):
    """Campo obrigatório vazio ou valor fora do esperado."""
