# lgpd-governanca

![Banner](assets/banner.svg)

[![CI](https://github.com/M2-Labor/snippet_lgpd-governanca/actions/workflows/ci.yml/badge.svg)](https://github.com/M2-Labor/snippet_lgpd-governanca/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) ![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![Tests](https://img.shields.io/badge/tests-14%20passed-brightgreen)

Governança de dados e **LGPD**: classificação de PII (CPF, e-mail, telefone),
anonimização, pseudonimização determinística, política de retenção e log de
auditoria. Stdlib only — zero dependências externas.

## Em 30 segundos

- **Problema:** automações internas manuseiam dados pessoais sem classificação, retenção ou trilha de auditoria.
- **Decisão:** classificar e anonimizar PII na entrada, pseudonimizar com sal, aplicar política de retenção e registrar ações em log.
- **Prova:** demo cobrindo CPF/e-mail/telefone + retenção + auditoria; 8 testes offline.
- **Limitação:** heurística por regex; pseudônimo com SHA-256 sem chave (produção exige HMAC/KMS).

## Como rodar

```bash
python run.py
```

Testes:

```bash
python -m pytest -q --cov=governanca --cov-report=term
```

## O que prova

- **Detecção de PII** em texto livre (CPF formatado/11 dígitos, e-mail, telefone)
- **Anonimização** com marcadores (`[CPF]`, `[EMAIL]`, `[TELEFONE]`)
- **Pseudonimização** SHA-256 com sal (determinística, não reversível)
- **Retenção** por data: descarta registros mais antigos que o limite
- **Log de auditoria** de consultas/exportações
- 8 testes offline

## Output real

```text
$ python run.py
pii: {'cpf': 1, 'email': 1, 'telefone': 1}
anonimizado: Cliente [CPF], email [EMAIL], telefone [TELEFONE].
pseudonimo: 99f9175b97360256
retencao 90 dias: [{'id': 1, 'data': '2026-12-01'}, {'id': 3, 'data': '2026-12-20'}]
auditoria: [{'ator': 'sistema', 'acao': 'consulta', 'alvo': 'cliente:1'}, {'ator': 'admin', 'acao': 'exportacao', 'alvo': 'relatorio:chamados'}]
```

## Logs estruturados (proposta 29 absorvida)

`logs.py` emite eventos em **JSON line** com `ts`, `nivel`, `correlation_id` e
`mensagem` anonimizada por `governanca.anonimizar` — 6 testes offline em
`test_logs.py`.

## Limitação

Heurística por regex — não substitui DLP nem inventário de dados. Pseudônimo
usa SHA-256 sem chave (adequado para amostras; produção exige HMAC/KMS).
Próximo passo: integrar com log estruturado e política de acesso por papel.

## Estrutura

```text
governanca.py     # PII, anonimização, retenção e auditoria
run.py            # demo offline
test_governanca.py
```
