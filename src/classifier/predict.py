"""Inferência do classificador (endpoint /triage)."""

import joblib
from sklearn.pipeline import Pipeline

from src.utils.config import CONFIG_PATH, load_config


def load_model() -> Pipeline:
    """Carrega o artefato local definido na configuração do projeto."""
    path = CONFIG_PATH.parents[1] / load_config()["paths"]["model"]
    return joblib.load(path)


def predict_category(text: str, model: Pipeline) -> dict[str, str | float]:
    """Retorna a categoria prevista e a confiança para um chamado."""
    probabilities = model.predict_proba([text])[0]
    best = probabilities.argmax()
    return {
        "category": str(model.classes_[best]),
        "confidence": float(probabilities[best]),
    }
