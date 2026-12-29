# triagem-demandas-ia

![Banner](assets/banner.svg)

[![CI](https://github.com/M2-Labor/snippet_triagem-demandas-ia/actions/workflows/ci.yml/badge.svg)](https://github.com/M2-Labor/snippet_triagem-demandas-ia/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) ![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![Tests](https://img.shields.io/badge/tests-9%20passed-brightgreen)

Triagem de demandas internas com **LLM estruturado**: classifica área,
prioridade, resumo e confiança; valida o contrato; baixa confiança ou resposta
inválida vai para **revisão humana** (fallback seguro). Stdlib only.

## Em 30 segundos

- **Problema:** demandas chegam em texto livre entre departamentos e viram fila sem classificação.
- **Decisão:** prompt estruturado + validação de área/prioridade/confiança + fallback com HITL quando o LLM falha.
- **Prova:** demo offline + 9 testes cobrindo contrato, confiança e fallback.
- **Limitação:** LLM roteirizado na demo; trocar por cliente real é substituir a função `llm`.

## Como rodar

```bash
python run.py
```

Testes:

```bash
python -m pytest -q --cov=triagem --cov-report=term
```

## O que prova

- Contrato de saída validado (área, prioridade, resumo, confiança 0–1)
- Limiar de confiança decide `revisao_humana`
- Falha do LLM (JSON inválido, campo fora da lista) não derruba o fluxo
- 9 testes offline

## Output real

```text
$ python run.py
Preciso reembolsar uma viagem de trabalho pendente -> {'area': 'Financeiro', 'prioridade': 'alta', 'resumo': 'Reembolso de viagem pendente há 10 dias', 'confianca': 0.92, 'revisao_humana': False, 'fallback': False}
Não consigo entrar no e-mail corporativo (reset de -> {'area': 'TI', 'prioridade': 'media', 'resumo': 'Reset de senha', 'confianca': 0.55, 'revisao_humana': True, 'fallback': False}
Rápido: mudar isso aí -> {'area': 'TI', 'prioridade': 'media', 'resumo': 'Rápido: mudar isso aí', 'confianca': 0.0, 'revisao_humana': True, 'fallback': True}
```

## Limitação

Não integra e-mail/portal nem roteia de fato para o sistema de destino.
Próximo passo: plugar em OpenRouter/OpenAI e registrar triagem em log estruturado.
