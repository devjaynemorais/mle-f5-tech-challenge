"""Exporta o dataset de chamados do Hugging Face para o CSV bruto."""

from pathlib import Path
from tempfile import TemporaryDirectory

from datasets import load_dataset

from src.utils.config import CONFIG_PATH, load_config

DATASET_ID = "Tobi-Bueck/customer-support-tickets"


def main() -> None:
    """Baixa o split publicado e substitui o CSV após concluir a exportação."""
    project_root = CONFIG_PATH.parents[1]
    output = project_root / load_config()["paths"]["raw_data"]
    tickets = load_dataset(DATASET_ID, split="train")

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp_dir:
        temporary_csv = Path(temp_dir) / output.name
        tickets.to_csv(str(temporary_csv), index=False)
        temporary_csv.replace(output)

    print(f"{len(tickets)} registros salvos em {output}")


if __name__ == "__main__":
    main()
