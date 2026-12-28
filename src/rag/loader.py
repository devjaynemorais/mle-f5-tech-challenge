"""Leitura dos manuais em PDF (data/manuals/)."""

from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader

from src.utils.config import CONFIG_PATH, load_config


def manuals_dir() -> Path:
    """Pasta dos manuais, definida em paths.manuals_dir."""
    return CONFIG_PATH.parents[1] / load_config()["paths"]["manuals_dir"]


def pdf_paths(directory: Path | None = None) -> list[Path]:
    """PDFs da pasta, em ordem estável."""
    return sorted((directory or manuals_dir()).glob("*.pdf"))


def load_pdfs(directory: Path | None = None) -> list:
    """Carrega os PDFs como documentos LangChain (uma página = um documento)."""
    paths = pdf_paths(directory)
    if not paths:
        raise FileNotFoundError(
            f"Nenhum PDF em {directory or manuals_dir()}. Coloque o manual lá."
        )
    docs = []
    for path in paths:
        for doc in PyPDFLoader(str(path)).load():
            doc.metadata["source"] = path.name
            doc.metadata["page"] = int(doc.metadata.get("page", 0)) + 1
            docs.append(doc)
    return docs
