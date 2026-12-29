"""Demo offline da triagem de demandas (LLM roteirizado).

Uso::

    python run.py
"""

from __future__ import annotations

import json

from triagem import Triador


def llm_roteirizado(prompt: str) -> str:
    """Simula um LLM que responde JSON válido conforme o texto da solicitação."""
    if "reembols" in prompt.lower():
        return json.dumps(
            {
                "area": "Financeiro",
                "prioridade": "alta",
                "resumo": "Reembolso de viagem pendente há 10 dias",
                "confianca": 0.92,
            }
        )
    if "e-mail" in prompt.lower():
        return json.dumps(
            {"area": "TI", "prioridade": "media", "resumo": "Reset de senha", "confianca": 0.55}
        )
    return "resposta fora do formato"


def main() -> int:
    """Executa a demo e imprime as triagens.

    Returns:
        ``0`` em sucesso.
    """
    triador = Triador(llm_roteirizado)
    for texto in (
        "Preciso reembolsar uma viagem de trabalho pendente há 10 dias no Financeiro.",
        "Não consigo entrar no e-mail corporativo (reset de senha).",
        "Rápido: mudar isso aí",
    ):
        print(texto[:50], "->", triador.triar(texto))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
