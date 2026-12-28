"""POST /chat: guardrails de entrada, RAG sobre o PDF, guardrails de saída."""

import logging
import time

from fastapi import APIRouter, HTTPException

from src.api.schemas import ChatIn, ChatOut
from src.guardrails.input_rules import check_input
from src.guardrails.output_checks import check_output
from src.rag import chain
from src.utils.config import load_config

logger = logging.getLogger(__name__)
router = APIRouter()


def _log(decision: str, started: float, **extra) -> None:
    """Log estruturado sem o texto da pergunta (pode conter dado pessoal)."""
    logger.info(
        "chat decision=%s latency_ms=%d %s",
        decision,
        (time.perf_counter() - started) * 1000,
        " ".join(f"{k}={v}" for k, v in extra.items()),
    )


@router.post(
    "/chat",
    response_model=ChatOut,
    responses={503: {"description": "RAG indisponível"}},
)
def chat(body: ChatIn) -> ChatOut:
    """Responde a dúvida do usuário baseada apenas no manual em PDF."""
    started = time.perf_counter()
    guardrails = load_config()["guardrails"]
    refusal = guardrails["refusal_message"]

    allowed, reason = check_input(body.question)
    if not allowed:
        _log("blocked_input", started, reason=reason)
        return ChatOut(answer=refusal, blocked=True)

    try:
        result = chain.answer(body.question)
    except chain.RagUnavailableError as exc:
        _log("unavailable", started)
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    if not result["grounded"]:
        _log("no_context", started)
        return ChatOut(answer=result["answer"], sources=[])

    if not check_output(result["answer"], result["sources"]):
        _log("blocked_output", started)
        return ChatOut(answer=refusal, blocked=True)

    _log("answered", started, sources=len(result["sources"]))
    return ChatOut(answer=result["answer"], sources=result["sources"])
