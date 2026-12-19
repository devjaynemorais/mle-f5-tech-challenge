import csv
import json
import subprocess
import sys
from pathlib import Path

import joblib

from src.classifier.data import load_and_clean, split_tickets
from src.classifier.train import create_pipeline

_PREVER_JOBLIB = """
import json
import sys
import joblib

modelo = joblib.load(sys.argv[1])
print(json.dumps(modelo.predict(json.loads(sys.argv[2])).tolist()))
"""


def test_split_mantem_textos_equivalentes_no_mesmo_conjunto(tmp_path):
    entrada = tmp_path / "tickets.csv"
    with entrada.open("w", encoding="utf-8", newline="") as arquivo:
        writer = csv.writer(arquivo)
        writer.writerow(["subject", "body", "queue", "language"])
        for fila in ("Billing", "Support"):
            for idioma in ("en", "de"):
                for indice in range(5):
                    assunto = f"{fila} {idioma} {indice}"
                    writer.writerow([assunto, "Aberto", fila, idioma])
                    writer.writerow([assunto.upper(), "  Aberto  ", fila, idioma])

    tickets = load_and_clean(entrada)
    treino, teste = split_tickets(tickets, test_size=0.2, seed=42)
    assert tickets["grupo_texto"].nunique() == 20
    assert len(treino) + len(teste) == len(tickets) == 40
    assert set(treino["grupo_texto"]).isdisjoint(teste["grupo_texto"])


def _prever_em_outro_processo(artefato, exemplos):
    comando = [sys.executable, "-B", "-X", "utf8", "-c", _PREVER_JOBLIB]
    resultado = subprocess.run(
        [*comando, str(artefato), json.dumps(exemplos)],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True,
        encoding="utf-8",
        check=True,
        timeout=30,
    )
    return json.loads(resultado.stdout)


def test_joblib_preserva_previsoes_em_outro_processo(tmp_path):
    parametros = {
        "seed": 42,
        "tfidf": {"ngram_range": [1, 2], "min_df": 1, "max_features": 100},
        "logistic_regression": {"class_weight": "balanced", "max_iter": 1000},
    }
    textos = ["Invoice paid", "Rechnung bezahlt", "Router offline", "Router defekt"]
    filas = ["Billing", "Billing", "Support", "Support"]
    exemplos = ["  INVOICE PAID  ", "Router\\ndefekt"]
    pipeline = create_pipeline(parametros).fit(textos, filas)
    artefato = tmp_path / "modelo.joblib"
    joblib.dump(pipeline, artefato)

    previsoes = pipeline.predict(exemplos).tolist()
    probabilidades = pipeline.predict_proba([textos[0], textos[-1]]).tolist()
    assert previsoes == ["Billing", "Support"]
    assert pipeline.predict_proba(exemplos).tolist() == probabilidades
    assert _prever_em_outro_processo(artefato, exemplos) == previsoes
