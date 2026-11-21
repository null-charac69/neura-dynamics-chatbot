"""Tests for embedding service."""
import pytest
from unittest.mock import patch, MagicMock
from src.embedding_service import EmbeddingManager, VectorDatabase


class TestEmbeddingManager:
    """Test cases for EmbeddingManager."""
    
    @pytest.fixture
    def embedding_manager(self):
        """Create an embedding manager instance."""
        return EmbeddingManager(api_key="test_key")
    
    def test_initialization(self, embedding_manager):
        """Test embedding manager initialization."""
        assert embedding_manager.api_key == "test_key"
    
    @patch('google.generativeai.embed_content')
    def test_generate_embeddings(self, mock_embed, embedding_manager):
        """Test embeddings generation."""
        mock_embed.return_value = {"embedding": [0.1, 0.2, 0.3]}
        
        texts = ["Hello", "World"]
        embeddings = embedding_manager.generate_embeddings(texts)
        
        assert embeddings is not None
        assert len(embeddings) == 2
    
    @patch('google.generativeai.embed_content')
    def test_generate_single_embedding(self, mock_embed, embedding_manager):
        """Test single embedding generation."""
        mock_embed.return_value = {"embedding": [0.1, 0.2, 0.3]}
        
        embedding = embedding_manager.generate_single_embedding("Test")
        
        assert embedding is not None
        assert embedding == [0.1, 0.2, 0.3]
    
    def test_no_api_key(self):
        """Test with no API key."""
        manager = EmbeddingManager(api_key="")
        # Should not raise error, just handle gracefully
        assert manager.api_key == ""


class TestVectorDatabase:
    """Test cases for VectorDatabase."""
    
    @pytest.fixture
    def vector_db(self):
        """Create a vector database instance."""
        return VectorDatabase()
    
    def test_initialization(self, vector_db):
        """Test vector database initialization."""
        assert vector_db.collection_name is not None
        assert vector_db.url is not None
    
    def test_search_no_client(self):
        """Test search with no client."""
        db = VectorDatabase(url="http://invalid:6333")
        result = db.search([0.1, 0.2, 0.3])
        
        # Should handle gracefully
        assert result is None or isinstance(result, list)
    
    def test_store_documents_no_client(self):
        """Test storing documents with no client."""
        db = VectorDatabase(url="http://invalid:6333")
        
        documents = [{"content": "test", "chunk_id": 0}]
        embeddings = [[0.1, 0.2, 0.3]]
        
        result = db.store_documents(documents, embeddings)
        
        assert result is False
