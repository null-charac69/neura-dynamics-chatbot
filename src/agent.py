"""LangGraph agent implementation for the AI pipeline."""
import logging
from typing import Dict, Any, Optional, List
from langgraph.graph import StateGraph, END
from langchain.schema import HumanMessage, AIMessage
from pydantic import BaseModel
from src.weather_service import WeatherService
from src.llm_processor import LLMProcessor
from src.embedding_service import EmbeddingManager, VectorDatabase
from src.pdf_processor import PDFProcessor
from src.config import settings

logger = logging.getLogger(__name__)


class PipelineState(BaseModel):
    """State object for the LangGraph pipeline."""
    
    query: str
    user_input: str = ""
    decision: str = "document"  # "weather" or "document"
    weather_data: Optional[str] = None
    document_context: Optional[List[str]] = None
    llm_response: Optional[str] = None
    error: Optional[str] = None
    
    class Config:
        arbitrary_types_allowed = True


class AIAgent:
    """Main AI agent coordinating the pipeline."""
    
    def __init__(self):
        """Initialize the AI agent."""
        self.weather_service = WeatherService()
        self.llm_processor = LLMProcessor()
        self.embedding_manager = EmbeddingManager()
        self.vector_db = VectorDatabase()
        self.pdf_processor = PDFProcessor()
        self.graph = self._build_graph()
    
    def _build_graph(self):
        """Build the LangGraph state graph.
        
        Returns:
            Compiled StateGraph
        """
        graph = StateGraph(dict)
        
        # Add nodes
        graph.add_node("decide_source", self._decide_source_node)
        graph.add_node("fetch_weather", self._fetch_weather_node)
        graph.add_node("search_documents", self._search_documents_node)
        graph.add_node("process_with_llm", self._process_with_llm_node)
        
        # Add edges
        graph.set_entry_point("decide_source")
        
        graph.add_conditional_edges(
            "decide_source",
            self._route_to_source,
            {
                "weather": "fetch_weather",
                "document": "search_documents"
            }
        )
        
        graph.add_edge("fetch_weather", "process_with_llm")
        graph.add_edge("search_documents", "process_with_llm")
        graph.add_edge("process_with_llm", END)
        
        return graph.compile()
    
    def _decide_source_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Node to decide whether to use weather or documents.
        
        Args:
            state: Current pipeline state
            
        Returns:
            Updated state
        """
        logger.info("Deciding data source...")
        
        query = state.get("query", "")
        decision = self.llm_processor.decide_source(query)
        
        state["decision"] = decision
        logger.info(f"Decision: {decision}")
        
        return state
    
    def _route_to_source(self, state: Dict[str, Any]) -> str:
        """Route to appropriate data source.
        
        Args:
            state: Current pipeline state
            
        Returns:
            Next node name
        """
        return state.get("decision", "document")
    
    def _fetch_weather_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Node to fetch weather data.
        
        Args:
            state: Current pipeline state
            
        Returns:
            Updated state
        """
        logger.info("Fetching weather data...")
        
        query = state.get("query", "")
        
        # Extract city name from query (simple extraction)
        words = query.lower().split()
        city = None
        
        for i, word in enumerate(words):
            if word in ["weather", "in", "for"] and i + 1 < len(words):
                city = words[i + 1].capitalize()
                break
        
        if not city:
            city = "London"  # Default city
        
        weather_data = self.weather_service.get_weather(city)
        
        if weather_data:
            weather_str = self.weather_service.format_weather_response(weather_data)
            state["weather_data"] = weather_str
            logger.info(f"Successfully fetched weather for {city}")
        else:
            state["error"] = f"Could not fetch weather for {city}"
            logger.error(state["error"])
        
        return state
    
    def _search_documents_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Node to search documents.
        
        Args:
            state: Current pipeline state
            
        Returns:
            Updated state
        """
        logger.info("Searching documents...")
        
        query = state.get("query", "")
        
        # Generate query embedding
        query_embedding = self.embedding_manager.generate_single_embedding(query)
        
        if query_embedding:
            # Search vector database
            results = self.vector_db.search(
                query_embedding,
                limit=settings.top_k_retrieval
            )
            
            if results:
                documents = [r["content"] for r in results]
                state["document_context"] = documents
                logger.info(f"Retrieved {len(documents)} documents")
            else:
                logger.warning("No documents found")
                state["document_context"] = []
        else:
            logger.error("Failed to generate query embedding")
            state["error"] = "Failed to generate query embedding"
        
        return state
    
    def _process_with_llm_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Node to process with LLM.
        
        Args:
            state: Current pipeline state
            
        Returns:
            Updated state
        """
        logger.info("Processing with LLM...")
        
        query = state.get("query", "")
        weather_data = state.get("weather_data")
        documents = state.get("document_context", [])
        
        if weather_data:
            context = weather_data
        elif documents:
            context = "\n\n".join(documents)
        else:
            context = ""
        
        response = self.llm_processor.process_query(query, context)
        state["llm_response"] = response
        
        if response:
            logger.info("LLM processing complete")
        else:
            state["error"] = "Failed to process query with LLM"
            logger.error(state["error"])
        
        return state
    
    def process(self, query: str) -> Dict[str, Any]:
        """Process a user query through the pipeline.
        
        Args:
            query: User query
            
        Returns:
            Pipeline output state
        """
        logger.info(f"Processing query: {query}")
        
        initial_state = {
            "query": query,
            "user_input": query,
            "decision": "document",
            "weather_data": None,
            "document_context": None,
            "llm_response": None,
            "error": None
        }
        
        try:
            result = self.graph.invoke(initial_state)
            logger.info("Query processed successfully")
            return result
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            initial_state["error"] = str(e)
            return initial_state
    
    def load_pdf(self, pdf_path: str) -> bool:
        """Load and index a PDF document.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            True if successful, False otherwise
        """
        logger.info(f"Loading PDF: {pdf_path}")
        
        # Process PDF
        chunks = self.pdf_processor.load_document(
            pdf_path,
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )
        
        if not chunks:
            logger.error("Failed to load PDF")
            return False
        
        # Create collection
        if not self.vector_db.create_collection():
            logger.error("Failed to create collection")
            return False
        
        # Generate embeddings
        texts = [chunk["content"] for chunk in chunks]
        embeddings = self.embedding_manager.generate_embeddings(texts)
        
        if not embeddings:
            logger.error("Failed to generate embeddings")
            return False
        
        # Store in database
        for chunk in chunks:
            chunk["source"] = pdf_path
        
        if self.vector_db.store_documents(chunks, embeddings):
            logger.info(f"Successfully loaded PDF with {len(chunks)} chunks")
            return True
        else:
            logger.error("Failed to store documents")
            return False
