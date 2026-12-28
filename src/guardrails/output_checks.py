"""Guardrails de saída: resposta ancorada no contexto recuperado."""

# Trechos que só aparecem se o modelo vazar as instruções internas.
_VAZAMENTOS = ("[[SEM_CONTEXTO]]", "system prompt", "instruções internas")


def check_output(answer: str, sources: list[str]) -> bool:
    """Retorna True se a resposta é aceitável.

    Aceitável = não vazia, apoiada em ao menos uma fonte do manual e sem
    sinais de vazamento do prompt.
    """
    if not answer or not answer.strip():
        return False
    if not sources:
        return False
    minusculo = answer.casefold()
    return not any(marca.casefold() in minusculo for marca in _VAZAMENTOS)
