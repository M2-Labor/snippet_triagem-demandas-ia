"""Triagem de demandas internas com LLM: área, prioridade e revisão humana.

Recebe texto livre de um departamento, chama um LLM injetável que devolve JSON
e valida o contrato: área permitida, prioridade permitida, resumo não vazio e
confiança entre 0 e 1. Baixa confiança ou resposta inválida vira revisão humana.
Stdlib only (transporte LLM real fica a cargo do chamador).
"""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any

AREAS = ("RH", "Financeiro", "TI", "Comercial", "Operacoes")
PRIORIDADES = ("baixa", "media", "alta")
LIMIAR_CONFIANCA = 0.6
LLM = Callable[[str], str]


def prompt_triagem(texto: str) -> str:
    """Monta o prompt de triagem.

    Args:
        texto: Solicitação do departamento.

    Returns:
        Prompt pedindo JSON com area, prioridade, resumo e confianca.
    """
    return (
        "Classifique a solicitação interna.\n"
        f"Área (escolha uma): {', '.join(AREAS)}.\n"
        f"Prioridade (escolha uma): {', '.join(PRIORIDADES)}.\n"
        "Responda APENAS JSON: "
        '{"area": "...", "prioridade": "...", "resumo": "...", "confianca": 0.0-1.0}\n'
        f"Solicitação: {texto}"
    )


def validar_triagem(dados: dict[str, Any]) -> dict[str, Any]:
    """Valida o contrato da resposta do LLM.

    Args:
        dados: Dicionário com area, prioridade, resumo e confianca.

    Returns:
        Dicionário normalizado.

    Raises:
        ValueError: Se algum campo estiver inválido ou ausente.
    """
    area = str(dados.get("area", ""))
    prioridade = str(dados.get("prioridade", ""))
    resumo = str(dados.get("resumo", "")).strip()
    confianca = dados.get("confianca")

    if area not in AREAS:
        raise ValueError(f"área inválida: {area!r}")
    if prioridade not in PRIORIDADES:
        raise ValueError(f"prioridade inválida: {prioridade!r}")
    if not resumo:
        raise ValueError("resumo não pode ser vazio")
    if not isinstance(confianca, (int, float)) or not 0 <= float(confianca) <= 1:
        raise ValueError(f"confiança inválida: {confianca!r}")

    return {
        "area": area,
        "prioridade": prioridade,
        "resumo": resumo,
        "confianca": round(float(confianca), 2),
    }


class Triador:
    """Triador que usa um LLM e aplica fallback seguro."""

    def __init__(self, llm: LLM, limiar_confianca: float = LIMIAR_CONFIANCA) -> None:
        """Configura o triador.

        Args:
            llm: Função que recebe o prompt e devolve texto (JSON esperado).
            limiar_confianca: Abaixo disso a demanda vai para revisão humana.
        """
        self.llm = llm
        self.limiar_confianca = limiar_confianca

    def triar(self, texto: str) -> dict[str, Any]:
        """Triagem com validação e fallback.

        Args:
            texto: Solicitação em texto livre.

        Returns:
            Triagem normalizada com ``revisao_humana``; em falha, fallback com
            ``fallback=True`` e ``revisao_humana=True``.
        """
        try:
            bruto = self.llm(prompt_triagem(texto))
            dados = validar_triagem(json.loads(bruto))
        except (json.JSONDecodeError, ValueError, TypeError):
            return {
                "area": "TI",
                "prioridade": "media",
                "resumo": texto.strip()[:80],
                "confianca": 0.0,
                "revisao_humana": True,
                "fallback": True,
            }

        dados["revisao_humana"] = dados["confianca"] < self.limiar_confianca
        dados["fallback"] = False
        return dados
