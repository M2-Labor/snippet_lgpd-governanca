"""Testes offline da governança LGPD."""

from __future__ import annotations

from datetime import date

import pytest

from governanca import (
    LogAuditoria,
    anonimizar,
    classificar_pii,
    filtrar_retencao,
    pseudonimizar,
)


def test_classifica_cpf_email_e_telefone() -> None:
    """Detecta cada tipo de PII presente."""
    texto = "123.456.789-09 maria@exemplo.com (13) 99999-8888"
    achados = classificar_pii(texto)
    assert achados["cpf"] == 1
    assert achados["email"] == 1
    assert achados["telefone"] == 1


def test_texto_sem_pii() -> None:
    """Texto limpo não retorna achados."""
    assert classificar_pii("chamado aberto sem dados pessoais") == {}


def test_anonimizar_remove_pii() -> None:
    """Anonimização substitui os dados por marcadores."""
    texto = "123.456.789-09 maria@exemplo.com (13) 99999-8888"
    resultado = anonimizar(texto)
    assert "123.456.789-09" not in resultado
    assert "maria@exemplo.com" not in resultado
    assert "[CPF]" in resultado and "[EMAIL]" in resultado and "[TELEFONE]" in resultado


def test_pseudonimizar_deterministico() -> None:
    """Mesmo valor + sal gera o mesmo pseudônimo."""
    a = pseudonimizar("maria@exemplo.com", sal="s1")
    b = pseudonimizar("maria@exemplo.com", sal="s1")
    c = pseudonimizar("maria@exemplo.com", sal="s2")
    assert a == b
    assert a != c
    assert len(a) == 16


def test_filtrar_retencao() -> None:
    """Registros mais antigos que o limite são removidos."""
    registros = [
        {"id": 1, "data": "2026-12-01"},
        {"id": 2, "data": "2025-01-01"},
    ]
    mantidos = filtrar_retencao(registros, limite_dias=90, hoje=date(2026, 12, 29))
    assert [r["id"] for r in mantidos] == [1]


def test_retencao_limite_negativo() -> None:
    """Limite negativo levanta ValueError."""
    with pytest.raises(ValueError, match="limite_dias"):
        filtrar_retencao([], limite_dias=-1, hoje=date(2026, 12, 29))


def test_log_auditoria_registra_eventos() -> None:
    """Log guarda a cópia dos eventos na ordem."""
    log = LogAuditoria()
    log.registrar("sistema", "consulta", "cliente:1")
    log.registrar("admin", "exportacao", "relatorio")
    eventos = log.eventos()
    assert eventos[0] == {"ator": "sistema", "acao": "consulta", "alvo": "cliente:1"}
    assert len(eventos) == 2


def test_log_auditoria_devolve_copia() -> None:
    """Alterar a lista retornada não afeta o log interno."""
    log = LogAuditoria()
    log.registrar("a", "b", "c")
    copia = log.eventos()
    copia.clear()
    assert len(log.eventos()) == 1
