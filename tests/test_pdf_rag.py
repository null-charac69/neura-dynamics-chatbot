from langchain_core.documents import Document

from app import pdf_rag


def test_split_documents_creates_chunks():
    docs = [Document(page_content="A" * 3000)]
    chunks = pdf_rag.split_documents(docs)
    # Should create more than one chunk due to chunk_size=1000
    assert len(chunks) >= 2


def test_build_rag_chain_works(monkeypatch):
    # Monkeypatch get_or_create_pdf_vector_store to avoid real Qdrant / PDF
    from unittest.mock import MagicMock

    # Create a mock vector store with as_retriever method
    fake_vs = MagicMock()
    fake_retriever = MagicMock()
    fake_retriever.invoke.return_value = []
    fake_vs.as_retriever.return_value = fake_retriever

    monkeypatch.setattr(pdf_rag, "get_or_create_pdf_vector_store", lambda: fake_vs)

    chain = pdf_rag.build_rag_chain()
    assert chain is not None


