"""Embedding generation and vector database management."""
import logging
from typing import List, Dict, Any, Optional
import google.generativeai as genai
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from src.config import settings

logger = logging.getLogger(__name__)


class EmbeddingManager:
    """Manages embeddings generation using Google's embedding model."""
    
    def __init__(self, api_key: str = None):
        """Initialize embedding manager.
        
        Args:
            api_key: Google API key for Gemini
        """
        self.api_key = api_key or settings.gemini_api_key
        if self.api_key:
            genai.configure(api_key=self.api_key)
    
    def generate_embeddings(self, texts: List[str], model: str = None) -> Optional[List[List[float]]]:
        """Generate embeddings for a list of texts.
        
        Args:
            texts: List of texts to embed
            model: Embedding model to use
            
        Returns:
            List of embedding vectors or None if failed
        """
        try:
            model = model or settings.embedding_model
            
            embeddings = []
            for text in texts:
                response = genai.embed_content(
                    model=model,
                    content=text
                )
                embeddings.append(response['embedding'])
            
            logger.info(f"Generated embeddings for {len(texts)} texts")
            return embeddings
            
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            return None
    
    def generate_single_embedding(self, text: str, model: str = None) -> Optional[List[float]]:
        """Generate embedding for a single text.
        
        Args:
            text: Text to embed
            model: Embedding model to use
            
        Returns:
            Embedding vector or None if failed
        """
        embeddings = self.generate_embeddings([text], model)
        return embeddings[0] if embeddings else None


class VectorDatabase:
    """Manages vector database operations using Qdrant."""
    
    def __init__(self, url: str = None, collection_name: str = None):
        """Initialize vector database.
        
        Args:
            url: Qdrant server URL
            collection_name: Name of the collection
        """
        self.url = url or settings.qdrant_url
        self.collection_name = collection_name or settings.qdrant_collection_name
        
        try:
            self.client = QdrantClient(url=self.url)
            logger.info(f"Connected to Qdrant at {self.url}")
        except Exception as e:
            logger.error(f"Failed to connect to Qdrant: {str(e)}")
            self.client = None
    
    def create_collection(self, vector_size: int = 768) -> bool:
        """Create a vector collection.
        
        Args:
            vector_size: Size of embedding vectors
            
        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            return False
        
        try:
            # Check if collection exists
            collections = self.client.get_collections()
            collection_names = [col.name for col in collections.collections]
            
            if self.collection_name in collection_names:
                logger.info(f"Collection {self.collection_name} already exists")
                return True
            
            # Create collection
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=vector_size,
                    distance=Distance.COSINE
                )
            )
            
            logger.info(f"Created collection {self.collection_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error creating collection: {str(e)}")
            return False
    
    def store_documents(self, documents: List[Dict[str, Any]], 
                       embeddings: List[List[float]]) -> bool:
        """Store documents with embeddings in vector database.
        
        Args:
            documents: List of document chunks
            embeddings: List of embedding vectors
            
        Returns:
            True if successful, False otherwise
        """
        if not self.client:
            return False
        
        try:
            points = []
            
            for idx, (doc, embedding) in enumerate(zip(documents, embeddings)):
                point = PointStruct(
                    id=idx,
                    vector=embedding,
                    payload={
                        "content": doc.get("content", ""),
                        "chunk_id": doc.get("chunk_id", idx),
                        "start_idx": doc.get("start_idx", 0),
                        "end_idx": doc.get("end_idx", 0),
                        "source": doc.get("source", "document")
                    }
                )
                points.append(point)
            
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            
            logger.info(f"Stored {len(points)} documents in vector database")
            return True
            
        except Exception as e:
            logger.error(f"Error storing documents: {str(e)}")
            return False
    
    def search(self, query_embedding: List[float], limit: int = 5) -> Optional[List[Dict[str, Any]]]:
        """Search for similar documents.
        
        Args:
            query_embedding: Embedding vector for query
            limit: Number of results to return
            
        Returns:
            List of similar documents or None if failed
        """
        if not self.client:
            return None
        
        try:
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit,
                with_payload=True
            )
            
            documents = []
            for result in results:
                documents.append({
                    "content": result.payload.get("content", ""),
                    "score": result.score,
                    "chunk_id": result.payload.get("chunk_id", -1),
                    "source": result.payload.get("source", "")
                })
            
            logger.info(f"Retrieved {len(documents)} documents from vector database")
            return documents
            
        except Exception as e:
            logger.error(f"Error searching vector database: {str(e)}")
            return None
    
    def clear_collection(self) -> bool:
        """Delete all documents from collection.
        
        Args:
            Returns: True if successful, False otherwise
        """
        if not self.client:
            return False
        
        try:
            self.client.delete_collection(collection_name=self.collection_name)
            logger.info(f"Cleared collection {self.collection_name}")
            return True
        except Exception as e:
            logger.error(f"Error clearing collection: {str(e)}")
            return False
