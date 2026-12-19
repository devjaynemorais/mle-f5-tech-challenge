"""Treina e registra o baseline de triagem com um teste reservado."""

import logging
import os
import platform
import sys
from hashlib import file_digest
from importlib.metadata import version
from io import TextIOWrapper
from pathlib import Path
from tempfile import TemporaryDirectory

import joblib
import mlflow
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer

from src.classifier.data import load_and_clean, normalizar_textos, split_tickets
from src.classifier.evaluation import save_evaluation, split_coverage, summary_metrics
from src.utils.config import CONFIG_PATH, load_config

LOGGER = logging.getLogger(__name__)
PROJECT_ROOT = CONFIG_PATH.parents[1]


def create_pipeline(classifier_config: dict) -> Pipeline:
    """Factory para um pipeline que recebe os textos brutos dos chamados."""
    tfidf = dict(classifier_config["tfidf"])
    tfidf["ngram_range"] = tuple(tfidf["ngram_range"])
    logistic = classifier_config["logistic_regression"]
    return Pipeline(
        [
            ("normalize", FunctionTransformer(normalizar_textos, validate=False)),
            ("tfidf", TfidfVectorizer(**tfidf)),
            (
                "classifier",
                LogisticRegression(random_state=classifier_config["seed"], **logistic),
            ),
        ]
    )


def run_parameters(config: dict, csv_path: Path) -> dict:
    """Identifica a entrada de dados, o ambiente e os parâmetros do baseline."""
    settings = config["classifier"]
    with csv_path.open("rb") as source:
        data_hash = file_digest(source, "sha256").hexdigest()
    libraries = ("scikit-learn", "pandas", "numpy", "scipy", "joblib", "mlflow")
    logistic = settings["logistic_regression"]
    return {
        "dataset_sha256": data_hash,
        "dataset_path": config["paths"]["raw_data"],
        "python_version": platform.python_version(),
        "seed": settings["seed"],
        "test_size_requested": settings["test_size"],
        "split_strategy": "stratified_group_kfold",
        "api_text_limit": config["validation"]["max_text_length"],
        **{f"{name}_version": version(name) for name in libraries},
        **{f"tfidf_{key}": value for key, value in settings["tfidf"].items()},
        **{f"logreg_{key}": value for key, value in logistic.items()},
    }


def publish_artifacts(
    model_path: Path,
    model: Pipeline,
    actual: pd.Series,
    predicted: pd.Series,
    language: pd.Series,
) -> None:
    """Publica os relatórios e o mesmo Joblib que será salvo localmente."""
    model_path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=model_path.parent) as temporary:
        directory = Path(temporary)
        staged_model = directory / model_path.name
        joblib.dump(model, staged_model, compress=3)
        save_evaluation(directory, actual, predicted, language)
        mlflow.log_artifact(str(staged_model), artifact_path="model")
        for report in sorted(directory.glob("*.csv")):
            mlflow.log_artifact(str(report), artifact_path="evaluation")
        staged_model.replace(model_path)


def length_metrics(texts: pd.Series, limit: int) -> dict[str, float]:
    """Mede a parcela do teste que excede o limite atual da API."""
    over_limit = texts.str.len().gt(limit)
    return {
        "test_over_api_length_limit": int(over_limit.sum()),
        "test_over_api_length_fraction": float(over_limit.mean()),
    }


def train_baseline(config: dict, train: pd.DataFrame, test: pd.DataFrame) -> None:
    """Ajusta apenas no treino e avalia uma vez no teste."""
    settings = config["classifier"]
    text, target = settings["text_column"], settings["target_column"]
    model_path = PROJECT_ROOT / config["paths"]["model"]
    model = create_pipeline(settings)
    LOGGER.info("Treinando com %d chamados e avaliando em %d", len(train), len(test))
    model.fit(train[text], train[target])
    actual = test[target]
    predicted = pd.Series(model.predict(test[text]), index=test.index)
    metrics = summary_metrics(actual, predicted)
    limit = config["validation"]["max_text_length"]
    mlflow.log_metrics({**metrics, **length_metrics(test[text], limit)})
    publish_artifacts(model_path, model, actual, predicted, test["language"])
    LOGGER.info("Métricas do teste: %s", metrics)
    LOGGER.info("Modelo salvo em %s", model_path)


def configure_tracking(tracking: dict) -> None:
    """Seleciona o servidor e o experimento da execução."""
    uri = os.getenv("MLFLOW_TRACKING_URI") or tracking["tracking_uri"]
    mlflow.set_tracking_uri(uri)
    mlflow.set_experiment(tracking["experiment_name"])


def log_dataset(
    parameters: dict, population: pd.DataFrame, train: pd.DataFrame, test: pd.DataFrame
) -> None:
    """Registra dados de origem e contagens agregadas do split."""
    mlflow.log_params({**parameters, "train_rows": len(train), "test_rows": len(test)})
    mlflow.log_dict(population.attrs["eligibility"], "evaluation/data_eligibility.json")
    mlflow.log_dict(split_coverage(train, test), "evaluation/split_coverage.json")


def main() -> None:
    """Executa o baseline dentro de uma execução do servidor de rastreamento."""
    # O MLflow imprime símbolos Unicode ao encerrar uma execução remota.
    if isinstance(sys.stdout, TextIOWrapper):
        sys.stdout.reconfigure(errors="backslashreplace")
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    config = load_config()
    csv_path = PROJECT_ROOT / config["paths"]["raw_data"]
    settings, tracking = config["classifier"], config["mlflow"]
    configure_tracking(tracking)
    parameters = run_parameters(config, csv_path)
    tickets = load_and_clean(csv_path)
    train, test = split_tickets(
        tickets, test_size=settings["test_size"], seed=settings["seed"]
    )
    with mlflow.start_run(run_name=tracking["run_name"]) as run:
        LOGGER.info("Run MLflow: %s", run.info.run_id)
        log_dataset(parameters, tickets, train, test)
        train_baseline(config, train, test)


if __name__ == "__main__":
    main()
