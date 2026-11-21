"""Tests for LLM processor."""
import pytest
from unittest.mock import patch, MagicMock
from src.llm_processor import LLMProcessor


class TestLLMProcessor:
    """Test cases for LLMProcessor."""
    
    @pytest.fixture
    def llm_processor(self):
        """Create an LLM processor instance."""
        return LLMProcessor(api_key="test_key")
    
    def test_initialization(self, llm_processor):
        """Test LLM processor initialization."""
        assert llm_processor.api_key == "test_key"
        assert llm_processor.temperature == 0.7
    
    def test_custom_temperature(self):
        """Test custom temperature."""
        processor = LLMProcessor(api_key="test_key", temperature=0.5)
        assert processor.temperature == 0.5
    
    @patch('langchain_google_genai.ChatGoogleGenerativeAI.invoke')
    def test_process_query(self, mock_invoke, llm_processor):
        """Test query processing."""
        mock_invoke.return_value = MagicMock(content="Test response")
        
        response = llm_processor.process_query("Test query")
        
        assert response == "Test response"
    
    @patch('langchain_google_genai.ChatGoogleGenerativeAI.invoke')
    def test_process_query_with_context(self, mock_invoke, llm_processor):
        """Test query processing with context."""
        mock_invoke.return_value = MagicMock(content="Contextual response")
        
        response = llm_processor.process_query("Query", context="Context")
        
        assert response == "Contextual response"
    
    def test_no_client(self):
        """Test without client."""
        processor = LLMProcessor(api_key="")
        response = processor.process_query("Query")
        
        assert response is None
    
    @patch('langchain_google_genai.ChatGoogleGenerativeAI.invoke')
    def test_decide_source_weather(self, mock_invoke, llm_processor):
        """Test weather source decision."""
        mock_invoke.return_value = MagicMock(content="weather")
        
        decision = llm_processor.decide_source("What's the weather in London?")
        
        assert decision == "weather"
    
    @patch('langchain_google_genai.ChatGoogleGenerativeAI.invoke')
    def test_decide_source_document(self, mock_invoke, llm_processor):
        """Test document source decision."""
        mock_invoke.return_value = MagicMock(content="document")
        
        decision = llm_processor.decide_source("Summarize this document")
        
        assert decision == "document"
    
    @patch('langchain_google_genai.ChatGoogleGenerativeAI.invoke')
    def test_summarize_text(self, mock_invoke, llm_processor):
        """Test text summarization."""
        mock_invoke.return_value = MagicMock(content="Summary")
        
        summary = llm_processor.summarize_text("Long text to summarize")
        
        assert summary == "Summary"
    
    @patch('langchain_google_genai.ChatGoogleGenerativeAI.invoke')
    def test_extract_answer(self, mock_invoke, llm_processor):
        """Test answer extraction."""
        mock_invoke.return_value = MagicMock(content="Answer")
        
        answer = llm_processor.extract_answer("Question", ["Document1", "Document2"])
        
        assert answer == "Answer"
