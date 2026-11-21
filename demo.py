"""Demo and performance testing script."""
import time
import logging
from pathlib import Path
from src.agent import AIAgent
from src.langsmith_evaluator import LangSmithEvaluator
from src.pdf_processor import PDFProcessor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Demo:
    """Demo scenarios for the pipeline."""
    
    def __init__(self):
        """Initialize demo."""
        self.agent = AIAgent()
        self.evaluator = LangSmithEvaluator()
    
    def demo_weather_queries(self):
        """Demo weather-related queries."""
        logger.info("\n" + "="*60)
        logger.info("DEMO 1: Weather Queries")
        logger.info("="*60)
        
        queries = [
            "What's the weather in London?",
            "Tell me about the weather in Tokyo",
            "Weather conditions in New York",
            "Is it raining in Paris?",
        ]
        
        for query in queries:
            logger.info(f"\nQuery: {query}")
            start_time = time.time()
            
            result = self.agent.process(query)
            elapsed = time.time() - start_time
            
            logger.info(f"Response: {result.get('llm_response', 'N/A')[:100]}...")
            logger.info(f"Decision: {result.get('decision')}")
            logger.info(f"Processing time: {elapsed:.2f}s")
    
    def demo_document_queries(self, pdf_path: str = None):
        """Demo document-related queries."""
        logger.info("\n" + "="*60)
        logger.info("DEMO 2: Document Queries")
        logger.info("="*60)
        
        # Load PDF if provided
        if pdf_path and Path(pdf_path).exists():
            logger.info(f"Loading PDF: {pdf_path}")
            success = self.agent.load_pdf(pdf_path)
            if success:
                logger.info("✅ PDF loaded successfully")
            else:
                logger.warning("❌ Failed to load PDF")
        else:
            logger.warning("No PDF provided for document demo")
        
        queries = [
            "What is this document about?",
            "Summarize the main points",
            "What are the key features?",
            "Tell me about the technology stack",
        ]
        
        for query in queries:
            logger.info(f"\nQuery: {query}")
            start_time = time.time()
            
            result = self.agent.process(query)
            elapsed = time.time() - start_time
            
            logger.info(f"Response: {result.get('llm_response', 'N/A')[:100]}...")
            logger.info(f"Decision: {result.get('decision')}")
            logger.info(f"Processing time: {elapsed:.2f}s")
    
    def demo_mixed_queries(self):
        """Demo mixed queries."""
        logger.info("\n" + "="*60)
        logger.info("DEMO 3: Mixed Queries")
        logger.info("="*60)
        
        queries = [
            "What's the weather in Berlin and what does the document say about weather?",
            "Compare weather in London vs information in the document",
            "Can you tell me about both weather and the document content?",
        ]
        
        for query in queries:
            logger.info(f"\nQuery: {query}")
            start_time = time.time()
            
            result = self.agent.process(query)
            elapsed = time.time() - start_time
            
            logger.info(f"Response: {result.get('llm_response', 'N/A')[:100]}...")
            logger.info(f"Decision: {result.get('decision')}")
            logger.info(f"Processing time: {elapsed:.2f}s")
    
    def demo_performance_metrics(self):
        """Test performance metrics."""
        logger.info("\n" + "="*60)
        logger.info("DEMO 4: Performance Metrics")
        logger.info("="*60)
        
        test_queries = [
            "Weather in London",
            "What is AI?",
            "Summarize document",
        ]
        
        times = []
        
        for query in test_queries:
            start = time.time()
            self.agent.process(query)
            elapsed = time.time() - start
            times.append(elapsed)
            logger.info(f"Query: {query:30} | Time: {elapsed:.3f}s")
        
        avg_time = sum(times) / len(times)
        max_time = max(times)
        min_time = min(times)
        
        logger.info(f"\nPerformance Summary:")
        logger.info(f"Average: {avg_time:.3f}s")
        logger.info(f"Min: {min_time:.3f}s")
        logger.info(f"Max: {max_time:.3f}s")
    
    def demo_evaluation_report(self):
        """Generate evaluation report."""
        logger.info("\n" + "="*60)
        logger.info("DEMO 5: Evaluation Report")
        logger.info("="*60)
        
        queries = [
            "Weather in London",
            "What is machine learning?",
            "Summarize this",
        ]
        
        results = []
        
        for query in queries:
            result = self.agent.process(query)
            
            evaluation = self.evaluator.evaluate_llm_response(
                query=query,
                response=result.get("llm_response", ""),
                context=""
            )
            
            results.append(evaluation)
        
        # Export report
        output_path = "logs/demo_evaluation_report.json"
        self.evaluator.export_evaluation_report(queries, results, output_path)
        logger.info(f"✅ Evaluation report saved to: {output_path}")
    
    def run_all_demos(self, pdf_path: str = None):
        """Run all demos."""
        logger.info("Starting Neura Dynamics Pipeline Demo")
        logger.info("="*60)
        
        try:
            self.demo_weather_queries()
            self.demo_document_queries(pdf_path)
            self.demo_mixed_queries()
            self.demo_performance_metrics()
            self.demo_evaluation_report()
            
            logger.info("\n" + "="*60)
            logger.info("✅ All demos completed successfully!")
            logger.info("="*60)
            
        except Exception as e:
            logger.error(f"Error during demo: {str(e)}", exc_info=True)


def run_demo():
    """Run the demo."""
    import sys
    
    pdf_path = sys.argv[1] if len(sys.argv) > 1 else None
    
    demo = Demo()
    demo.run_all_demos(pdf_path)


if __name__ == "__main__":
    run_demo()
