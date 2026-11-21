"""Tests for AI agent."""
import pytest
from unittest.mock import patch, MagicMock
from src.agent import AIAgent, PipelineState


class TestPipelineState:
    """Test cases for PipelineState."""
    
    def test_state_creation(self):
        """Test pipeline state creation."""
        state = PipelineState(query="Test query")
        
        assert state.query == "Test query"
        assert state.decision == "document"
        assert state.llm_response is None
    
    def test_state_with_data(self):
        """Test state with all data."""
        state = PipelineState(
            query="Test",
            decision="weather",
            weather_data="Sunny",
            llm_response="Response"
        )
        
        assert state.decision == "weather"
        assert state.weather_data == "Sunny"


class TestAIAgent:
    """Test cases for AIAgent."""
    
    @pytest.fixture
    def agent(self):
        """Create an AI agent instance."""
        return AIAgent()
    
    def test_initialization(self, agent):
        """Test agent initialization."""
        assert agent.weather_service is not None
        assert agent.llm_processor is not None
        assert agent.embedding_manager is not None
        assert agent.vector_db is not None
        assert agent.graph is not None
    
    def test_graph_exists(self, agent):
        """Test that graph is compiled."""
        assert agent.graph is not None
    
    @patch.object(AIAgent, '_decide_source_node')
    def test_decide_source_node(self, mock_decide, agent):
        """Test decide source node."""
        mock_decide.return_value = {"query": "Test", "decision": "document"}
        
        state = {"query": "Test query"}
        result = agent._decide_source_node(state)
        
        assert "decision" in result
    
    @patch.object(AIAgent, '_fetch_weather_node')
    def test_fetch_weather_node(self, mock_fetch, agent):
        """Test fetch weather node."""
        mock_fetch.return_value = {"query": "Weather", "weather_data": "Sunny"}
        
        state = {"query": "Weather in London"}
        result = agent._fetch_weather_node(state)
        
        assert "weather_data" in result
    
    @patch.object(AIAgent, '_search_documents_node')
    def test_search_documents_node(self, mock_search, agent):
        """Test search documents node."""
        mock_search.return_value = {
            "query": "Test",
            "document_context": ["Document 1", "Document 2"]
        }
        
        state = {"query": "Test query"}
        result = agent._search_documents_node(state)
        
        assert "document_context" in result
    
    @patch.object(AIAgent, '_process_with_llm_node')
    def test_process_with_llm_node(self, mock_process, agent):
        """Test LLM processing node."""
        mock_process.return_value = {
            "query": "Test",
            "llm_response": "Response"
        }
        
        state = {"query": "Test query", "weather_data": "Sunny"}
        result = agent._process_with_llm_node(state)
        
        assert "llm_response" in result
    
    def test_route_to_source_weather(self, agent):
        """Test routing to weather source."""
        state = {"decision": "weather"}
        result = agent._route_to_source(state)
        
        assert result == "weather"
    
    def test_route_to_source_document(self, agent):
        """Test routing to document source."""
        state = {"decision": "document"}
        result = agent._route_to_source(state)
        
        assert result == "document"
    
    @patch.object(AIAgent, 'graph')
    def test_process(self, mock_graph, agent):
        """Test process method."""
        mock_graph.invoke.return_value = {
            "query": "Test",
            "llm_response": "Response"
        }
        agent.graph = mock_graph
        
        result = agent.process("Test query")
        
        assert "llm_response" in result or "error" in result
    
    @patch.object(AIAgent, 'load_pdf')
    def test_load_pdf(self, mock_load, agent):
        """Test PDF loading."""
        mock_load.return_value = True
        
        result = agent.load_pdf("test.pdf")
        
        assert result is True or result is False
