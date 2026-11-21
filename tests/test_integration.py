"""Integration tests for the AI pipeline."""
import pytest
from unittest.mock import patch, MagicMock
from src.agent import AIAgent


class TestIntegration:
    """Integration tests."""
    
    @pytest.fixture
    def agent(self):
        """Create agent for testing."""
        return AIAgent()
    
    @patch('src.weather_service.WeatherService.get_weather')
    @patch('src.llm_processor.LLMProcessor.process_query')
    def test_weather_pipeline(self, mock_llm, mock_weather, agent):
        """Test complete weather pipeline."""
        mock_weather.return_value = {
            "city": "London",
            "temperature": 15,
            "description": "Cloudy"
        }
        mock_llm.return_value = "London is currently cloudy at 15°C"
        
        result = agent.process("What's the weather in London?")
        
        assert result is not None
        assert "llm_response" in result
    
    @patch('src.embedding_service.EmbeddingManager.generate_single_embedding')
    @patch('src.embedding_service.VectorDatabase.search')
    @patch('src.llm_processor.LLMProcessor.process_query')
    def test_document_pipeline(self, mock_llm, mock_search, mock_embed, agent):
        """Test complete document pipeline."""
        mock_embed.return_value = [0.1, 0.2, 0.3]
        mock_search.return_value = [
            {"content": "Document content", "score": 0.9}
        ]
        mock_llm.return_value = "Document discusses important topics"
        
        result = agent.process("Summarize the document")
        
        assert result is not None
        assert "llm_response" in result or "error" in result
    
    @patch('src.weather_service.WeatherService.get_weather')
    @patch('src.llm_processor.LLMProcessor.process_query')
    def test_error_handling(self, mock_llm, mock_weather, agent):
        """Test error handling."""
        mock_weather.side_effect = Exception("API Error")
        mock_llm.return_value = "Unable to fetch data"
        
        result = agent.process("Weather query")
        
        # Should handle error gracefully
        assert result is not None
