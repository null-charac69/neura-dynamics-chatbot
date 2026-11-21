"""Tests for LangSmith evaluator."""
import pytest
from unittest.mock import patch, MagicMock
from src.langsmith_evaluator import LangSmithEvaluator


class TestLangSmithEvaluator:
    """Test cases for LangSmithEvaluator."""
    
    @pytest.fixture
    def evaluator(self):
        """Create an evaluator instance."""
        return LangSmithEvaluator()
    
    def test_initialization(self, evaluator):
        """Test evaluator initialization."""
        # Should initialize without errors
        assert evaluator is not None
    
    def test_evaluate_llm_response(self, evaluator):
        """Test LLM response evaluation."""
        metrics = evaluator.evaluate_llm_response(
            query="Test query",
            response="This is a test response",
            context="Test context"
        )
        
        assert "timestamp" in metrics
        assert "query_length" in metrics
        assert "response_length" in metrics
        assert "response_provided" in metrics
    
    def test_evaluate_llm_response_no_response(self, evaluator):
        """Test evaluation with no response."""
        metrics = evaluator.evaluate_llm_response(
            query="Test query",
            response="",
            context=""
        )
        
        assert metrics["response_provided"] is False
    
    def test_evaluate_retrieval(self, evaluator):
        """Test retrieval evaluation."""
        metrics = evaluator.evaluate_retrieval(
            query="Test query",
            retrieved_docs=["Doc1", "Doc2", "Doc3"]
        )
        
        assert "timestamp" in metrics
        assert "documents_retrieved" in metrics
        assert metrics["documents_retrieved"] == 3
    
    def test_evaluate_retrieval_with_scores(self, evaluator):
        """Test retrieval evaluation with relevance scores."""
        metrics = evaluator.evaluate_retrieval(
            query="Test query",
            retrieved_docs=["Doc1", "Doc2"],
            relevance_scores=[0.9, 0.7]
        )
        
        assert "avg_relevance_score" in metrics
        assert metrics["avg_relevance_score"] == 0.8
    
    def test_evaluate_weather_fetch_success(self, evaluator):
        """Test weather fetch evaluation success."""
        weather_data = {
            "temperature": 20,
            "description": "Sunny"
        }
        
        metrics = evaluator.evaluate_weather_fetch(
            city="London",
            weather_data=weather_data
        )
        
        assert metrics["success"] is True
        assert metrics["city"] == "London"
    
    def test_evaluate_weather_fetch_failure(self, evaluator):
        """Test weather fetch evaluation failure."""
        metrics = evaluator.evaluate_weather_fetch(
            city="London",
            weather_data=None,
            error="API Error"
        )
        
        assert metrics["success"] is False
        assert metrics["error"] == "API Error"
    
    def test_export_evaluation_report(self, evaluator, tmp_path):
        """Test exporting evaluation report."""
        queries = ["Query1", "Query2"]
        results = [
            {"query_length": 6, "response_length": 100},
            {"query_length": 6, "response_length": 150}
        ]
        
        output_path = str(tmp_path / "report.json")
        success = evaluator.export_evaluation_report(queries, results, output_path)
        
        assert success is True
