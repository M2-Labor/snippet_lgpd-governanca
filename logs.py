"""Log estruturado para automações: JSON line, correlation-id e mascaramento.

Absorve a proposta 29 (observabilidade/logs) no snippet de LGPD: cada evento é
uma linha JSON com ``ts``, ``nivel``, ``correlation_id`` e ``mensagem``;
a mensagem passa por :func:`governanca.anonimizar` antes de ser registrada.
Stdlib only.
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from typing import Any

from governanca import anonimizar

NIVEIS = ("info", "warn", "error")


class LogEstruturado:
    """Coletor de eventos em JSON com correlation id."""

    def __init__(
        self,
        correlation_id: str,
        relogio: Callable[[], float] = time.time,
    ) -> None:
        """Configura o logger.

        Args:
            correlation_id: Identificador da requisição/fluxo.
            relogio: Fonte de tempo injetável (segundos).
        """
        self.correlation_id = correlation_id
        self._relogio = relogio
        self._eventos: list[dict[str, Any]] = []

    def emitir(self, nivel: str, mensagem: str, **campos: Any) -> str:
        """Registra um evento e devolve a linha JSON.

        Args:
            nivel: ``info``, ``warn`` ou ``error``.
            mensagem: Texto do evento (PII é anonimizada).
            **campos: Campos extras (ex.: ``ator``, ``acao``).

        Returns:
            Linha JSON do evento.

        Raises:
            ValueError: Se ``nivel`` for inválido.
        """
        if nivel not in NIVEIS:
            raise ValueError(f"nível inválido: {nivel!r}")
        registro: dict[str, Any] = {
            "ts": round(float(self._relogio()), 3),
            "nivel": nivel,
            "correlation_id": self.correlation_id,
            "mensagem": anonimizar(mensagem),
            **campos,
        }
        self._eventos.append(registro)
        return json.dumps(registro, ensure_ascii=False, sort_keys=True)

    def eventos(self) -> list[dict[str, Any]]:
        """Retorna uma cópia dos eventos registrados."""
        return list(self._eventos)
