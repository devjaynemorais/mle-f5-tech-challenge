"""Chunking do texto (params em config.yaml)."""

from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.utils.config import load_config


def split_documents(docs: list) -> list:
    """Quebra os documentos em chunks com overlap."""
    rag = load_config()["rag"]
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=rag["chunk_size"],
        chunk_overlap=rag["chunk_overlap"],
    )
    return splitter.split_documents(docs)
