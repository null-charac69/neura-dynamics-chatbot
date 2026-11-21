"""Main entry point for the pipeline."""
import logging
import sys
from pathlib import Path
from src.agent import AIAgent
from src.langsmith_evaluator import LangSmithEvaluator
from src.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('logs/pipeline.log')
    ]
)

logger = logging.getLogger(__name__)


def main():
    """Main function for running the pipeline."""
    
    logger.info("=" * 60)
    logger.info("Starting Neura Dynamics AI Pipeline")
    logger.info("=" * 60)
    
    try:
        # Initialize components
        logger.info("Initializing components...")
        agent = AIAgent()
        evaluator = LangSmithEvaluator()
        
        # Example usage
        test_queries = [
            "What's the weather in London?",
            "What information is in the document?",
            "Tell me about the weather in Paris"
        ]
        
        results = []
        
        for query in test_queries:
            logger.info(f"\nProcessing query: {query}")
            
            # Process query
            result = agent.process(query)
            
            # Evaluate response
            evaluation = evaluator.evaluate_llm_response(
                query=query,
                response=result.get("llm_response", ""),
                context="\n".join(result.get("document_context", [])) 
                        if result.get("document_context") 
                        else (result.get("weather_data") or "")
            )
            
            results.append({
                "query": query,
                "response": result.get("llm_response", ""),
                "decision": result.get("decision", ""),
                "evaluation": evaluation
            })
            
            # Log response
            logger.info(f"Response: {result.get('llm_response', 'No response')}")
            logger.info(f"Decision: {result.get('decision', 'N/A')}")
        
        # Export evaluation report
        logger.info("\nExporting evaluation report...")
        evaluator.export_evaluation_report(
            test_queries,
            [r["evaluation"] for r in results],
            "logs/evaluation_report.json"
        )
        
        logger.info("=" * 60)
        logger.info("Pipeline execution completed successfully")
        logger.info("=" * 60)
        
        return results
        
    except Exception as e:
        logger.error(f"Error in pipeline: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
