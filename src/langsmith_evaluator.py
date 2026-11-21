"""LangSmith evaluation and monitoring module."""
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
import json
from langsmith import Client
from langsmith.schemas import Run, Example
from src.config import settings

logger = logging.getLogger(__name__)


class LangSmithEvaluator:
    """Handles LangSmith evaluation and logging."""
    
    def __init__(self):
        """Initialize LangSmith evaluator."""
        if settings.langsmith_enabled and settings.langsmith_api_key:
            try:
                self.client = Client(api_key=settings.langsmith_api_key)
                self.project_name = settings.langsmith_project
                logger.info(f"Connected to LangSmith project: {self.project_name}")
            except Exception as e:
                logger.warning(f"Failed to connect to LangSmith: {str(e)}")
                self.client = None
        else:
            self.client = None
            logger.info("LangSmith disabled")
    
    def log_run(self, run_name: str, inputs: Dict[str, Any], 
                outputs: Dict[str, Any], run_type: str = "chain") -> Optional[str]:
        """Log a run to LangSmith.
        
        Args:
            run_name: Name of the run
            inputs: Input data
            outputs: Output data
            run_type: Type of run (chain, agent, tool)
            
        Returns:
            Run ID or None
        """
        if not self.client:
            return None
        
        try:
            run = self.client.create_run(
                name=run_name,
                run_type=run_type,
                inputs=inputs,
                project_name=self.project_name,
            )
            
            self.client.update_run(
                run.id,
                outputs=outputs,
                end_time=datetime.now().isoformat()
            )
            
            logger.info(f"Logged run to LangSmith: {run.id}")
            return str(run.id)
            
        except Exception as e:
            logger.error(f"Error logging to LangSmith: {str(e)}")
            return None
    
    def evaluate_llm_response(self, query: str, response: str, 
                             context: str = "") -> Dict[str, Any]:
        """Evaluate LLM response quality.
        
        Args:
            query: Original query
            response: LLM response
            context: Context used
            
        Returns:
            Evaluation metrics
        """
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "query_length": len(query),
            "response_length": len(response),
            "context_length": len(context),
            "query": query,
            "response": response,
            "context_available": len(context) > 0,
        }
        
        # Response quality heuristics
        if response:
            metrics["response_provided"] = True
            metrics["response_completeness"] = len(response) > 50
            metrics["response_relevance"] = "answer" in response.lower() or "information" in response.lower()
        else:
            metrics["response_provided"] = False
            metrics["response_completeness"] = False
            metrics["response_relevance"] = False
        
        # Log evaluation
        self.log_run(
            "evaluation",
            inputs={"query": query},
            outputs=metrics,
            run_type="evaluator"
        )
        
        return metrics
    
    def evaluate_retrieval(self, query: str, retrieved_docs: List[str],
                          relevance_scores: Optional[List[float]] = None) -> Dict[str, Any]:
        """Evaluate document retrieval quality.
        
        Args:
            query: Query string
            retrieved_docs: Retrieved documents
            relevance_scores: Relevance scores (if available)
            
        Returns:
            Retrieval metrics
        """
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "documents_retrieved": len(retrieved_docs),
            "avg_doc_length": sum(len(doc) for doc in retrieved_docs) / len(retrieved_docs) if retrieved_docs else 0,
        }
        
        if relevance_scores:
            metrics["avg_relevance_score"] = sum(relevance_scores) / len(relevance_scores)
            metrics["min_relevance_score"] = min(relevance_scores)
            metrics["max_relevance_score"] = max(relevance_scores)
        
        # Log evaluation
        self.log_run(
            "retrieval_evaluation",
            inputs={"query": query},
            outputs=metrics,
            run_type="evaluator"
        )
        
        return metrics
    
    def evaluate_weather_fetch(self, city: str, weather_data: Optional[Dict[str, Any]],
                              error: Optional[str] = None) -> Dict[str, Any]:
        """Evaluate weather fetch operation.
        
        Args:
            city: City name
            weather_data: Fetched weather data
            error: Error message if any
            
        Returns:
            Weather fetch metrics
        """
        metrics = {
            "timestamp": datetime.now().isoformat(),
            "city": city,
            "success": weather_data is not None,
            "error": error,
            "data_available": bool(weather_data),
        }
        
        if weather_data:
            metrics["temperature"] = weather_data.get("temperature")
            metrics["description"] = weather_data.get("description")
        
        # Log evaluation
        self.log_run(
            "weather_fetch",
            inputs={"city": city},
            outputs=metrics,
            run_type="tool"
        )
        
        return metrics
    
    def get_run_summary(self, run_id: str) -> Optional[Dict[str, Any]]:
        """Get summary of a logged run.
        
        Args:
            run_id: Run ID from LangSmith
            
        Returns:
            Run summary or None
        """
        if not self.client:
            return None
        
        try:
            run = self.client.read_run(run_id)
            
            summary = {
                "run_id": str(run.id),
                "name": run.name,
                "run_type": run.run_type,
                "status": run.status,
                "start_time": run.start_time.isoformat() if run.start_time else None,
                "end_time": run.end_time.isoformat() if run.end_time else None,
                "inputs": run.inputs,
                "outputs": run.outputs,
                "error": run.error,
            }
            
            return summary
            
        except Exception as e:
            logger.error(f"Error retrieving run summary: {str(e)}")
            return None
    
    def export_evaluation_report(self, queries: List[str], 
                                results: List[Dict[str, Any]],
                                output_path: str = "logs/evaluation_report.json") -> bool:
        """Export evaluation report to file.
        
        Args:
            queries: List of queries
            results: List of evaluation results
            output_path: Path to save report
            
        Returns:
            True if successful, False otherwise
        """
        try:
            report = {
                "timestamp": datetime.now().isoformat(),
                "total_queries": len(queries),
                "results": results,
                "summary": {
                    "avg_response_length": sum(r.get("response_length", 0) for r in results) / len(results) if results else 0,
                    "success_rate": sum(1 for r in results if r.get("response_provided")) / len(results) if results else 0,
                }
            }
            
            with open(output_path, "w") as f:
                json.dump(report, f, indent=2)
            
            logger.info(f"Exported evaluation report to {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error exporting evaluation report: {str(e)}")
            return False
