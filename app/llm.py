from functools import lru_cache

from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

from .config import get_settings


@lru_cache(maxsize=1)
def get_chat_model() -> ChatGoogleGenerativeAI:
    """Return a configured Gemini chat model instance."""
    settings = get_settings()
    return ChatGoogleGenerativeAI(
        model=settings.gemini.model,
        api_key=settings.gemini.api_key,
        temperature=0.1,
    )


@lru_cache(maxsize=1)
def get_embeddings() -> GoogleGenerativeAIEmbeddings:
    """Return a configured Gemini embeddings instance."""
    settings = get_settings()
    return GoogleGenerativeAIEmbeddings(
        model="models/text-embedding-004",
        api_key=settings.gemini.api_key,
    )



