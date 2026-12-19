"""POST /triage: classifica o chamado com o modelo clássico."""

from fastapi import APIRouter, HTTPException, Request

from src.api.schemas import TicketIn, TriageOut
from src.classifier.predict import predict_category

router = APIRouter()


@router.post(
    "/triage",
    response_model=TriageOut,
    responses={503: {"description": "Modelo indisponível"}},
)
def triage(ticket: TicketIn, request: Request) -> TriageOut:
    """Classifica a categoria do chamado."""
    model = request.app.state.triage_model
    if model is None:
        raise HTTPException(status_code=503, detail="Modelo de triagem indisponível.")
    return TriageOut(**predict_category(ticket.text, model))
