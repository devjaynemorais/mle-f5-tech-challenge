"""Métricas e diagnósticos agregados para a triagem."""

from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score


def summary_metrics(actual: pd.Series, predicted: pd.Series) -> dict[str, float]:
    """Calcula as métricas nas filas com chamados reais no recorte."""
    labels = sorted(actual.unique())
    return {
        "accuracy": accuracy_score(actual, predicted),
        "macro_f1": f1_score(
            actual, predicted, labels=labels, average="macro", zero_division=0
        ),
        "weighted_f1": f1_score(actual, predicted, average="weighted", zero_division=0),
    }


def confusion_table(actual: pd.Series, predicted: pd.Series) -> pd.DataFrame:
    """Gera a matriz com a mesma ordem de filas nos dois eixos."""
    labels = sorted(set(actual) | set(predicted))
    matrix = confusion_matrix(actual, predicted, labels=labels)
    return pd.DataFrame(
        matrix,
        index=pd.Index(labels, name="actual_queue"),
        columns=pd.Index(labels, name="predicted_queue"),
    )


def queue_report(confusion: pd.DataFrame) -> pd.DataFrame:
    """Calcula suporte, acertos, erros, precisão, recall e F1 por fila."""
    support = confusion.sum(axis=1)
    predicted = confusion.sum(axis=0).rename_axis(support.index.name)
    correct = pd.Series(confusion.to_numpy().diagonal(), index=support.index)
    precision = correct.div(predicted.where(predicted.ne(0))).fillna(0)
    recall = correct.div(support.where(support.ne(0))).fillna(0)
    f1_denominator = (support + predicted).replace(0, float("nan"))
    return pd.DataFrame(
        {
            "support": support,
            "predicted": predicted,
            "correct": correct,
            "errors": support - correct,
            "precision": precision,
            "recall": recall,
            "f1": (2 * correct).div(f1_denominator).fillna(0),
        }
    )


def language_report(
    actual: pd.Series, predicted: pd.Series, language: pd.Series
) -> pd.DataFrame:
    """Compara idiomas nas filas efetivamente presentes em cada recorte."""
    rows = []
    for code, group in actual.groupby(language):
        metrics = summary_metrics(group, predicted.loc[group.index])
        rows.append(
            {
                "language": code,
                "support": len(group),
                "queues": group.nunique(),
                **metrics,
            }
        )
    return pd.DataFrame(rows).set_index("language")


def split_coverage(train: pd.DataFrame, test: pd.DataFrame) -> dict:
    """Resume idioma, fila e desvio de participação relativo à base elegível."""
    columns = ["queue", "language"]
    combined = pd.concat(
        [train[columns].assign(split="train"), test[columns].assign(split="test")]
    )
    counts = pd.crosstab([combined["queue"], combined["language"]], combined["split"])
    queues = counts.groupby(level="queue").sum()
    population_share = queues.sum(axis=1) / len(combined)
    for split in ("train", "test"):
        queues[f"{split}_gap_pp"] = (
            (queues[split] / queues[split].sum() - population_share).mul(100).round(4)
        )
    return {
        "queue_language": counts.reset_index().to_dict("records"),
        "queue": queues.reset_index().to_dict("records"),
    }


def save_evaluation(
    directory: Path, actual: pd.Series, predicted: pd.Series, language: pd.Series
) -> None:
    """Salva os diagnósticos com dados agregados e sem textos de chamados."""
    matrix = confusion_table(actual, predicted)
    matrix.to_csv(directory / "confusion_matrix.csv", encoding="utf-8")
    queue_report(matrix).sort_values("errors", ascending=False).to_csv(
        directory / "metrics_by_queue.csv", encoding="utf-8"
    )
    language_report(actual, predicted, language).to_csv(
        directory / "metrics_by_language.csv", encoding="utf-8"
    )
    pd.crosstab(actual, language).to_csv(
        directory / "queue_support_by_language.csv", encoding="utf-8"
    )
