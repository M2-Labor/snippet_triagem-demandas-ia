"""Testes offline da triagem de demandas."""

from __future__ import annotations

import json
from collections.abc import Callable

import pytest

from triagem import Triador, prompt_triagem, validar_triagem


def _llm_fixo(payload: dict) -> Callable[[str], str]:
    bruto = json.dumps(payload)

    def _llm(_prompt: str) -> str:
        return bruto

    return _llm


BASE = {"area": "Financeiro", "prioridade": "alta", "resumo": "Reembolso", "confianca": 0.9}


def test_prompt_lista_areas_e_prioridades() -> None:
    """Prompt contém áreas, prioridades e a solicitação."""
    prompt = prompt_triagem("teste")
    assert "RH" in prompt and "Financeiro" in prompt
    assert "baixa" in prompt and "alta" in prompt
    assert "teste" in prompt


def test_validar_ok() -> None:
    """Payload válido é normalizado."""
    dados = validar_triagem({**BASE, "confianca": 0.876})
    assert dados["area"] == "Financeiro"
    assert dados["confianca"] == 0.88


def test_validar_area_invalida() -> None:
    """Área fora da lista levanta ValueError."""
    with pytest.raises(ValueError, match="área"):
        validar_triagem({**BASE, "area": "Juridico"})


def test_validar_prioridade_invalida() -> None:
    """Prioridade fora da lista levanta ValueError."""
    with pytest.raises(ValueError, match="prioridade"):
        validar_triagem({**BASE, "prioridade": "urgente"})


def test_validar_resumo_vazio() -> None:
    """Resumo vazio levanta ValueError."""
    with pytest.raises(ValueError, match="resumo"):
        validar_triagem({**BASE, "resumo": "  "})


def test_validar_confianca_fora_da_faixa() -> None:
    """Confiança fora de 0–1 levanta ValueError."""
    with pytest.raises(ValueError, match="confiança"):
        validar_triagem({**BASE, "confianca": 1.5})


def test_triar_confiavel_nao_vai_para_revisao() -> None:
    """Confiança acima do limiar dispensa revisão humana."""
    r = Triador(_llm_fixo(BASE)).triar("reembolso")
    assert r["area"] == "Financeiro"
    assert r["revisao_humana"] is False
    assert r["fallback"] is False


def test_triar_baixa_confianca_vai_para_revisao() -> None:
    """Confiança abaixo do limiar marca revisão humana."""
    r = Triador(_llm_fixo({**BASE, "confianca": 0.4})).triar("reembolso")
    assert r["revisao_humana"] is True


def test_triar_resposta_invalida_usa_fallback() -> None:
    """JSON quebrado ou área inválida cai no fallback com revisão."""
    r = Triador(lambda _p: "desculpe, não sei responder").triar("mudar senha")
    assert r["fallback"] is True
    assert r["revisao_humana"] is True
    assert r["area"] == "TI"
