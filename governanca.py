"""Governança de dados e LGPD: classificação de PII, anonimização e auditoria.

Demonstra boas práticas de proteção de dados em automações internas:
detecta dados pessoais (CPF, e-mail, telefone), anonimiza, aplica política de
retenção por data e registra ações em log de auditoria. Stdlib only.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Iterable
from datetime import date

PADROES_PII = {
    "cpf": re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|\b\d{11}\b"),
    "email": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
    "telefone": re.compile(r"(?:\+?55\s?)?\(?\d{2}\)?\s?9?\d{4}-?\d{4}\b"),
}


def classificar_pii(texto: str) -> dict[str, int]:
    """Conta ocorrências de dados pessoais no texto.

    Args:
        texto: Texto a analisar.

    Returns:
        Dicionário tipo -> quantidade (apenas tipos encontrados).
    """
    achados: dict[str, int] = {}
    for tipo, padrao in PADROES_PII.items():
        total = len(padrao.findall(texto))
        if total:
            achados[tipo] = total
    return achados


def anonimizar(texto: str) -> str:
    """Substitui PII por marcadores.

    Args:
        texto: Texto original.

    Returns:
        Texto com CPF, e-mail e telefone mascarados.
    """
    resultado = PADROES_PII["cpf"].sub("[CPF]", texto)
    resultado = PADROES_PII["email"].sub("[EMAIL]", resultado)
    return PADROES_PII["telefone"].sub("[TELEFONE]", resultado)


def pseudonimizar(texto: str, sal: str) -> str:
    """Gera pseudônimo determinístico para o texto (hash com sal).

    Args:
        texto: Valor original.
        sal: Segredo usado no hash.

    Returns:
        Hash SHA-256 em hexadecimal (16 caracteres).
    """
    digest = hashlib.sha256(f"{sal}:{texto}".encode()).hexdigest()
    return digest[:16]


def filtrar_retencao(registros: Iterable[dict[str, object]], limite_dias: int, hoje: date) -> list[dict[str, object]]:
    """Mantém apenas registros dentro da política de retenção.

    Args:
        registros: Registros com campo ``data`` (YYYY-MM-DD).
        limite_dias: Idade máxima permitida em dias.
        hoje: Data de referência.

    Returns:
        Registros cuja idade é menor ou igual a ``limite_dias``.

    Raises:
        ValueError: Se ``limite_dias`` for negativo.
    """
    if limite_dias < 0:
        raise ValueError("limite_dias não pode ser negativo")
    mantidos: list[dict[str, object]] = []
    for registro in registros:
        data_registro = date.fromisoformat(str(registro["data"]))
        if (hoje - data_registro).days <= limite_dias:
            mantidos.append(registro)
    return mantidos


class LogAuditoria:
    """Log em memória de ações sobre dados sensíveis."""

    def __init__(self) -> None:
        """Cria um log vazio."""
        self._eventos: list[dict[str, str]] = []

    def registrar(self, ator: str, acao: str, alvo: str) -> None:
        """Registra uma ação no log de auditoria.

        Args:
            ator: Usuário/sistema que executou a ação.
            acao: Ação realizada (ex.: ``consulta``, ``exportacao``).
            alvo: Recurso afetado (ex.: id do cliente).
        """
        self._eventos.append({"ator": ator, "acao": acao, "alvo": alvo})

    def eventos(self) -> list[dict[str, str]]:
        """Retorna uma cópia dos eventos registrados."""
        return list(self._eventos)
