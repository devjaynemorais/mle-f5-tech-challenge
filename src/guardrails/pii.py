"""Privacy by Design: mascara PII (CPF, e-mail, telefone) antes do LLM."""

import re

_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_CNPJ = re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b")
_CPF = re.compile(r"(?<!\d)\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)")
_CARTAO = re.compile(r"(?<!\d)(?:\d{4}[ -]?){3}\d{4}(?!\d)")
# (+55) (DDD) 9XXXX-XXXX ou fixo; exige DDD para não pegar números soltos.
_TELEFONE = re.compile(
    r"(?<!\d)(?:\+?55[\s-]?)?(?:\(\d{2}\)|\d{2})[\s-]?9?\d{4}[\s-]?\d{4}(?!\d)"
)


def _cpf_valido(digitos: str) -> bool:
    """Valida os dígitos verificadores (evita mascarar números aleatórios)."""
    if len(digitos) != 11 or digitos == digitos[0] * 11:
        return False
    for tamanho in (9, 10):
        pesos = range(tamanho + 1, 1, -1)
        soma = sum(int(d) * p for d, p in zip(digitos[:tamanho], pesos, strict=True))
        if (soma * 10 % 11) % 10 != int(digitos[tamanho]):
            return False
    return True


def _mascara_cpf(match: re.Match) -> str:
    texto = match.group()
    digitos = re.sub(r"\D", "", texto)
    # Formatado (000.000.000-00) sempre mascara; só dígitos exige CPF válido.
    if re.search(r"[.-]", texto) or _cpf_valido(digitos):
        return "[CPF]"
    return texto


def redact_pii(text: str) -> str:
    """Substitui PII por placeholders antes de enviar ao provedor de LLM."""
    text = _EMAIL.sub("[EMAIL]", text)
    text = _CNPJ.sub("[CNPJ]", text)
    text = _CPF.sub(_mascara_cpf, text)
    text = _CARTAO.sub("[CARTAO]", text)
    return _TELEFONE.sub("[TELEFONE]", text)
