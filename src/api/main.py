"""Aplicação FastAPI: /health, /triage (Etapa 1) e /chat (Etapa 2)."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.api.routes_chat import router as chat_router
from src.api.routes_triage import router as triage_router
from src.classifier.predict import load_model

LOGGER = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Carrega o classificador de triagem na inicialização."""
    try:
        app.state.triage_model = load_model()
    except FileNotFoundError:
        LOGGER.warning("Artefato de triagem ausente. Execute make train.")
        app.state.triage_model = None
    try:
        yield
    finally:
        app.state.triage_model = None


app = FastAPI(title="Copilot de Suporte", lifespan=lifespan)
app.include_router(triage_router)
app.include_router(chat_router)


@app.get("/health")
def health() -> dict:
    """Liveness da API."""
    return {"status": "ok"}
