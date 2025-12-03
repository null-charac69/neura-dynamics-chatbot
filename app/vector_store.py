from typing import Any, Dict, Iterable, Optional

from langchain_core.documents import Document
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

from .config import get_settings
from .llm import get_embeddings


def get_qdrant_client() -> QdrantClient:
    """Create a Qdrant client instance."""
    settings = get_settings().qdrant
    return QdrantClient(url=settings.url, api_key=settings.api_key)


def ensure_collection_exists(collection_name: str) -> None:
    """Create the collection if it doesn't exist."""
    client = get_qdrant_client()
    try:
        client.get_collection(collection_name)
    except Exception:
        # Collection doesn't exist, create it
        # Get embedding dimension from the embeddings model
        embeddings = get_embeddings()
        # Test embedding to get dimension
        test_embedding = embeddings.embed_query("test")
        vector_size = len(test_embedding)
        
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE,
            ),
        )


def get_qdrant_vector_store(
    collection_name: Optional[str] = None,
) -> QdrantVectorStore:
    """Return a QdrantVectorStore for the configured collection."""
    settings = get_settings()
    coll_name = collection_name or settings.qdrant.collection_name
    
    # Ensure collection exists before creating QdrantVectorStore
    ensure_collection_exists(coll_name)
    
    return QdrantVectorStore(
        client=get_qdrant_client(),
        collection_name=coll_name,
        embedding=get_embeddings(),
    )


def upsert_documents(
    docs: Iterable[Document],
    collection_name: Optional[str] = None,
) -> QdrantVectorStore:
    """Upsert documents into Qdrant and return the vector store instance."""
    # Ensure collection exists and get vector store
    vs = get_qdrant_vector_store(collection_name=collection_name)
    # Add documents (collection is guaranteed to exist at this point)
    vs.add_documents(list(docs))
    return vs


