"""Prepara tickets e mantém textos equivalentes juntos na divisão da base."""

from collections.abc import Iterable, Iterator
from pathlib import Path
from unicodedata import normalize

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

COLUMNS = ("subject", "body", "queue", "language")
LANGUAGES = ("en", "de")


def normalizar_texto(texto: str) -> str:
    """Normaliza Unicode, caixa, escapes de quebra de linha e espaços."""
    sem_escapes = texto.replace(r"\n", " ").replace(r"\r", " ").replace(r"\t", " ")
    return " ".join(normalize("NFC", sem_escapes).lower().split())


def normalizar_textos(textos: Iterable[str]) -> list[str]:
    """Aplica a mesma normalização a todos os textos do pipeline."""
    return [normalizar_texto(texto) for texto in textos]


def _read_csv(csv_path: Path) -> pd.DataFrame:
    tickets = pd.read_csv(
        csv_path, usecols=lambda name: name in COLUMNS, dtype="string"
    )
    missing = sorted(set(COLUMNS) - set(tickets.columns))
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {', '.join(missing)}")
    return tickets


def _eligible_tickets(tickets: pd.DataFrame, normalized: pd.Series) -> pd.DataFrame:
    missing_queue = tickets["queue"].fillna("").str.strip().eq("")
    empty_text = normalized.eq("")
    unsupported_language = ~tickets["language"].isin(LANGUAGES)
    eligible = ~(missing_queue | empty_text | unsupported_language)
    result = tickets.loc[eligible].copy()
    result["grupo_texto"] = pd.factorize(normalized.loc[eligible])[0]
    result.attrs["eligibility"] = {
        "total_rows": len(tickets),
        "eligible_rows": len(result),
        "excluded_rows": int((~eligible).sum()),
        "missing_queue": int(missing_queue.sum()),
        "empty_text": int(empty_text.sum()),
        "unsupported_language": int(unsupported_language.sum()),
    }
    return result


def load_and_clean(csv_path: Path) -> pd.DataFrame:
    """Combina assunto e corpo e seleciona a população elegível do CSV."""
    tickets = _read_csv(csv_path)
    tickets["texto_original"] = (
        tickets["subject"].fillna("").str.cat(tickets["body"].fillna(""), sep="\n")
    )
    normalized = tickets["texto_original"].map(normalizar_texto)
    return _eligible_tickets(tickets, normalized)


def _missing_coverage(
    tickets: pd.DataFrame, subset: pd.DataFrame
) -> dict[str, list[str]]:
    return {
        column: sorted(set(tickets[column]) - set(subset[column]))
        for column in ("queue", "language")
    }


def _split_score(
    tickets: pd.DataFrame, train: pd.DataFrame, test: pd.DataFrame, test_size: float
) -> tuple[int, float]:
    target = tickets["queue"].value_counts(normalize=True)
    missing = sum(
        len(values)
        for subset in (train, test)
        for values in _missing_coverage(tickets, subset).values()
    )
    class_gap = sum(
        (subset["queue"].value_counts(normalize=True).sub(target, fill_value=0))
        .abs()
        .sum()
        for subset in (train, test)
    )
    return missing, abs(len(test) / len(tickets) - test_size) + class_gap / 2


def _candidate_splits(
    tickets: pd.DataFrame, test_size: float, seed: int
) -> Iterator[tuple[pd.DataFrame, pd.DataFrame]]:
    minority_fraction = min(test_size, 1 - test_size)
    n_splits = min(
        round(1 / minority_fraction),
        tickets["grupo_texto"].nunique(),
        int(tickets["queue"].value_counts().max()),
    )
    splitter = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    for left, right in splitter.split(
        tickets, tickets["queue"], tickets["grupo_texto"]
    ):
        train_index, test_index = (right, left) if test_size > 0.5 else (left, right)
        yield tickets.iloc[train_index], tickets.iloc[test_index]


def _validate_split(
    tickets: pd.DataFrame, train: pd.DataFrame, test: pd.DataFrame
) -> None:
    if not set(train["grupo_texto"]).isdisjoint(test["grupo_texto"]):
        raise RuntimeError("A divisão contém grupos de texto compartilhados.")
    for name, subset in (("treino", train), ("teste", test)):
        missing = {
            key: value
            for key, value in _missing_coverage(tickets, subset).items()
            if value
        }
        if missing:
            raise ValueError(f"Divisão sem cobertura no {name}: {missing}")


def split_tickets(
    tickets: pd.DataFrame, *, test_size: float, seed: int
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Seleciona a divisão agrupada mais próxima do tamanho e proporção desejados."""
    if not 0 < test_size < 1 or tickets.empty:
        raise ValueError("Use tickets elegíveis e uma fração de teste entre 0 e 1.")
    groups_per_queue = tickets.groupby("queue")["grupo_texto"].nunique()
    insufficient = groups_per_queue[groups_per_queue < 2].index.tolist()
    if insufficient:
        raise ValueError(
            f"Filas com menos de dois grupos de texto: {', '.join(insufficient)}"
        )
    candidates = _candidate_splits(tickets, test_size, seed)
    train, test = min(
        candidates, key=lambda split: _split_score(tickets, *split, test_size)
    )
    _validate_split(tickets, train, test)
    return train.copy(), test.copy()
