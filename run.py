"""Demo offline de governança de dados / LGPD.

Uso::

    python run.py
"""

from __future__ import annotations

from datetime import date

from governanca import (
    LogAuditoria,
    anonimizar,
    classificar_pii,
    filtrar_retencao,
    pseudonimizar,
)
from logs import LogEstruturado


def main() -> int:
    """Executa a demo e imprime os resultados.

    Returns:
        ``0`` em sucesso.
    """
    texto = "Cliente 123.456.789-09, email maria@exemplo.com, telefone (13) 99999-8888."
    print("pii:", classificar_pii(texto))
    print("anonimizado:", anonimizar(texto))
    print("pseudonimo:", pseudonimizar("maria@exemplo.com", sal="segredo-demo"))

    registros = [
        {"id": 1, "data": "2026-12-01"},
        {"id": 2, "data": "2025-01-01"},
        {"id": 3, "data": "2026-12-20"},
    ]
    print("retencao 90 dias:", filtrar_retencao(registros, 90, date(2026, 12, 29)))

    log = LogAuditoria()
    log.registrar("sistema", "consulta", "cliente:1")
    log.registrar("admin", "exportacao", "relatorio:chamados")
    print("auditoria:", log.eventos())

    estruturado = LogEstruturado(correlation_id="demo-1", relogio=lambda: 0.0)
    print("log json:", estruturado.emitir("info", "consulta cliente maria@exemplo.com"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
