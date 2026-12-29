"""Testes offline do log estruturado."""

from __future__ import annotations

import json

import pytest

from logs import LogEstruturado


def _log() -> LogEstruturado:
    return LogEstruturado(correlation_id="req-1", relogio=lambda: 123.4567)


def test_emite_json_com_campos() -> None:
    """Linha JSON contém ts, nivel, correlation_id e mensagem."""
    linha = _log().emitir("info", "iniciou", ator="sistema")
    dado = json.loads(linha)
    assert dado == {
        "ts": 123.457,
        "nivel": "info",
        "correlation_id": "req-1",
        "mensagem": "iniciou",
        "ator": "sistema",
    }


def test_anonimiza_pii_na_mensagem() -> None:
    """CPF e e-mail são mascarados antes de registrar."""
    linha = _log().emitir("info", "cliente 123.456.789-09 email a@b.com")
    dado = json.loads(linha)
    assert "123.456.789-09" not in dado["mensagem"]
    assert "[CPF]" in dado["mensagem"]
    assert "[EMAIL]" in dado["mensagem"]


def test_niveis_validos() -> None:
    """Aceita info, warn e error."""
    log = _log()
    for nivel in ("info", "warn", "error"):
        assert json.loads(log.emitir(nivel, "ok"))["nivel"] == nivel


def test_nivel_invalido() -> None:
    """Nível fora da lista levanta ValueError."""
    with pytest.raises(ValueError, match="nível"):
        _log().emitir("debug", "x")


def test_eventos_acumulam_e_devolvem_copia() -> None:
    """Eventos ficam no histórico e a lista retornada é cópia."""
    log = _log()
    log.emitir("info", "a")
    log.emitir("warn", "b")
    eventos = log.eventos()
    assert len(eventos) == 2
    eventos.clear()
    assert len(log.eventos()) == 2


def test_correlation_id_preservado() -> None:
    """Todos os eventos carregam o mesmo correlation_id."""
    log = _log()
    dado = json.loads(log.emitir("error", "falhou"))
    assert dado["correlation_id"] == "req-1"
