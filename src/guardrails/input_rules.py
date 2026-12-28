"""Guardrails de entrada: palavras proibidas e tentativas de ignorar o PDF."""

import re
import unicodedata
from functools import lru_cache

from src.utils.config import load_config


def _normalizar(texto: str) -> str:
    """Minúsculas e sem acento, para comparar sem se enganar com 'Instruções'."""
    sem_acento = unicodedata.normalize("NFD", texto)
    sem_acento = "".join(c for c in sem_acento if not unicodedata.combining(c))
    return " ".join(sem_acento.casefold().split())


@lru_cache(maxsize=1)
def _regras() -> tuple[re.Pattern | None, list[re.Pattern]]:
    cfg = load_config().get("guardrails", {})
    termos = [re.escape(_normalizar(t)) for t in cfg.get("blocked_terms") or []]
    proibidos = re.compile(rf"\b(?:{'|'.join(termos)})\b") if termos else None
    injecoes = [re.compile(_normalizar(p)) for p in cfg.get("injection_patterns") or []]
    return proibidos, injecoes


def check_input(question: str) -> tuple[bool, str | None]:
    """Retorna (permitido, motivo_do_bloqueio)."""
    proibidos, injecoes = _regras()
    texto = _normalizar(question)
    if proibidos and proibidos.search(texto):
        return False, "termo_proibido"
    if any(padrao.search(texto) for padrao in injecoes):
        return False, "tentativa_de_ignorar_o_manual"
    return True, None
