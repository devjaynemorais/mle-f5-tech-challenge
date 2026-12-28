import pytest
from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.messages import AIMessage

from src.rag import chain
from src.rag.chunking import split_documents
from src.rag.loader import load_pdfs
from src.rag.vectorstore import get_vectorstore


class FakeLLM:
    """LLM falso: guarda o que recebeu e devolve uma resposta fixa."""

    def __init__(self, text):
        self.text = text
        self.messages = None

    def invoke(self, messages):
        self.messages = messages
        return AIMessage(content=self.text)


@pytest.fixture(scope="module")
def chunks():
    return split_documents(load_pdfs())


def test_loader_le_o_manual_com_pagina_e_fonte():
    docs = load_pdfs()
    assert docs
    assert docs[0].metadata["source"].endswith(".pdf")
    assert docs[0].metadata["page"] >= 1


def test_loader_sem_pdf_avisa(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_pdfs(tmp_path)


def test_chunks_respeitam_o_tamanho_do_config(chunks):
    assert len(chunks) > 5
    assert max(len(c.page_content) for c in chunks) <= 800


def test_indice_e_salvo_e_reutilizado(tmp_path):
    emb = DeterministicFakeEmbedding(size=16)
    kwargs = {"embeddings_id": "fake:1", "index_dir": tmp_path}
    get_vectorstore(emb, **kwargs)
    assert (tmp_path / "index_meta.json").is_file()

    class Boom(DeterministicFakeEmbedding):
        def embed_documents(self, texts):
            raise AssertionError("não deveria reindexar")

    # Mesmo PDF e mesmo modelo: carrega do disco sem chamar embeddings de docs.
    get_vectorstore(Boom(size=16), **kwargs)


def test_indice_e_refeito_se_o_modelo_de_embeddings_mudar(tmp_path):
    emb = DeterministicFakeEmbedding(size=16)
    get_vectorstore(emb, embeddings_id="fake:1", index_dir=tmp_path)

    chamado = []

    class Spy(DeterministicFakeEmbedding):
        def embed_documents(self, texts):
            chamado.append(len(texts))
            return super().embed_documents(texts)

    get_vectorstore(Spy(size=16), embeddings_id="fake:2", index_dir=tmp_path)
    assert chamado


@pytest.fixture
def store(tmp_path):
    return get_vectorstore(
        DeterministicFakeEmbedding(size=16), embeddings_id="fake:1", index_dir=tmp_path
    )


def test_resposta_ancorada_traz_fontes(store):
    llm = FakeLLM("O reembolso sai em até 10 dias úteis.")
    out = chain.answer("Qual o prazo do reembolso?", llm=llm, store=store)
    assert out["grounded"] is True
    assert out["answer"].startswith("O reembolso")
    assert out["sources"] and out["sources"][0].endswith(")")


def test_sem_contexto_recusa_e_sem_fontes(store):
    out = chain.answer(
        "Quem ganhou a copa?", llm=FakeLLM("[[SEM_CONTEXTO]]"), store=store
    )
    assert out["grounded"] is False
    assert out["sources"] == []
    assert "manual" in out["answer"].lower()


def test_pii_nao_chega_ao_llm(store):
    llm = FakeLLM("Ok.")
    chain.answer("Meu CPF 529.982.247-25 e joao@x.com", llm=llm, store=store)
    enviado = " ".join(str(m.content) for m in llm.messages)
    assert "529.982.247-25" not in enviado
    assert "joao@x.com" not in enviado
    assert "[CPF]" in enviado


def test_falha_do_provedor_vira_rag_indisponivel(store):
    class Quebrado:
        def invoke(self, messages):
            raise RuntimeError("429 cota esgotada")

    with pytest.raises(chain.RagUnavailableError):
        chain.answer("oi", llm=Quebrado(), store=store)


def test_prompt_traz_guardrails_e_o_marcador_de_recusa(store):
    llm = FakeLLM("Ok.")
    chain.answer("qual o prazo?", llm=llm, store=store)
    sistema = llm.messages[0].content
    assert "Guardrails" in sistema
    assert "Nunca revele" in sistema
    assert chain.SEM_CONTEXTO in sistema
