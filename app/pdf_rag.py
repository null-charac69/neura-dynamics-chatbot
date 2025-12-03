from __future__ import annotations

from functools import lru_cache
from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.runnables import RunnableParallel, RunnablePassthrough
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from .config import get_settings
from .llm import get_chat_model
from .vector_store import get_qdrant_vector_store, upsert_documents


def load_pdf_documents() -> List[Document]:
    """Load documents from the configured PDF path."""
    settings = get_settings()
    loader = PyPDFLoader(settings.pdf_path)
    return loader.load()


def split_documents(docs: List[Document]) -> List[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )
    return splitter.split_documents(docs)


@lru_cache(maxsize=1)
def get_or_create_pdf_vector_store():
    """Create (or reuse) a Qdrant vector store with embedded PDF chunks."""
    raw_docs = load_pdf_documents()
    chunks = split_documents(raw_docs)
    # Tag these as coming from the PDF corpus
    for d in chunks:
        d.metadata["source_type"] = "pdf"
    return upsert_documents(chunks)


def build_rag_chain():
    """Build a RAG chain that retrieves from Qdrant and summarizes."""
    vs = get_or_create_pdf_vector_store()
    retriever = vs.as_retriever(search_kwargs={"k": 4})

    prompt = ChatPromptTemplate.from_template(
        "You are a helpful assistant.\n"
        "Use the following context from a PDF to answer the question.\n\n"
        "Context:\n{context}\n\n"
        "Question: {question}\n\n"
        "If the context does not contain the answer, say so explicitly."
    )

    def format_docs(docs: List[Document]) -> str:
        return "\n\n".join(d.page_content for d in docs)

    chain = (
        RunnableParallel(
            context=retriever | format_docs,
            question=RunnablePassthrough(),
        )
        | prompt
        | get_chat_model()
        | StrOutputParser()
    )
    return chain


def answer_pdf_question(question: str) -> str:
    """Convenience helper for answering a question using the PDF RAG chain."""
    chain = build_rag_chain()
    return chain.invoke(question)


