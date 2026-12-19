from unittest.mock import Mock

import numpy as np
import pytest
from fastapi.testclient import TestClient

from src.api import main


def test_triage_usa_as_probabilidades_do_modelo_carregado(monkeypatch):
    model = Mock(classes_=["Technical Support", "Billing and Payments"])
    model.predict_proba.return_value = np.array([[0.25, 0.75]])
    loader = Mock(return_value=model)
    monkeypatch.setattr(main, "load_model", loader)
    with TestClient(main.app) as client:
        for text in ("Duplicate invoice", "Doppelte Rechnung"):
            response = client.post("/triage", json={"text": text})
            assert response.status_code == 200
            assert response.json() == {
                "category": "Billing and Payments",
                "confidence": 0.75,
            }
            model.predict_proba.assert_called_with([text])
    loader.assert_called_once()


@pytest.mark.parametrize("text", ["", " \n\t ", "a" * 1001])
def test_triage_rejeita_texto_invalido(monkeypatch, text):
    model = Mock()
    monkeypatch.setattr(main, "load_model", lambda: model)
    with TestClient(main.app) as client:
        assert client.post("/triage", json={"text": text}).status_code == 422
    model.predict_proba.assert_not_called()


def test_triage_retorna_503_sem_artefato(monkeypatch):
    monkeypatch.setattr(main, "load_model", Mock(side_effect=FileNotFoundError))
    with TestClient(main.app) as client:
        assert client.get("/health").json() == {"status": "ok"}
        response = client.post("/triage", json={"text": "Duplicate invoice"})
        assert response.status_code == 503
