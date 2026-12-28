"""Banco vetorial local (FAISS), com cache em disco para poupar chamadas."""

import hashlib
import json
from pathlib import Path

from langchain_community.vectorstores import FAISS

from src.rag.chunking import split_documents
from src.rag.llm import embedding_fingerprint, get_embeddings
from src.rag.loader import load_pdfs, pdf_paths
from src.utils.config import CONFIG_PATH, load_config

_META = "index_meta.json"


def build_vectorstore(chunks: list, embeddings=None):
    """Gera embeddings e indexa os chunks."""
    return FAISS.from_documents(chunks, embeddings or get_embeddings())


def _index_dir() -> Path:
    return CONFIG_PATH.parents[1] / load_config()["rag"]["index_dir"]


def _fingerprint(docs_dir: Path | None, embeddings_id: str) -> str:
    """Muda se o PDF, o chunking ou o modelo de embeddings mudarem."""
    rag = load_config()["rag"]
    h = hashlib.sha256()
    for path in pdf_paths(docs_dir):
        h.update(path.name.encode())
        h.update(path.read_bytes())
    h.update(f"{rag['chunk_size']}:{rag['chunk_overlap']}:{embeddings_id}".encode())
    return h.hexdigest()


def get_vectorstore(
    embeddings=None,
    *,
    embeddings_id: str | None = None,
    docs_dir: Path | None = None,
    index_dir: Path | None = None,
):
    """Carrega o índice salvo se ainda vale; senão indexa os PDFs e salva.

    Reaproveitar o índice evita gastar a cota de embeddings a cada start.
    """
    index_dir = index_dir or _index_dir()
    embeddings_id = embeddings_id or embedding_fingerprint()
    fingerprint = _fingerprint(docs_dir, embeddings_id)
    meta_file = index_dir / _META
    embeddings = embeddings or get_embeddings()

    if meta_file.is_file():
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        if meta.get("fingerprint") == fingerprint:
            # Índice criado por este mesmo código, em disco local.
            return FAISS.load_local(
                str(index_dir), embeddings, allow_dangerous_deserialization=True
            )

    store = build_vectorstore(split_documents(load_pdfs(docs_dir)), embeddings)
    index_dir.mkdir(parents=True, exist_ok=True)
    store.save_local(str(index_dir))
    meta_file.write_text(json.dumps({"fingerprint": fingerprint}), encoding="utf-8")
    return store
