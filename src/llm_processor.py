"""LLM integration module for Gemini."""
import logging
from typing import Optional, List, Dict, Any
import google.generativeai as genai
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage
from src.config import settings

logger = logging.getLogger(__name__)


class LLMProcessor:
    """Processes text using Google's Gemini LLM."""
    
    def __init__(self, api_key: str = None, model: str = None, temperature: float = None):
        """Initialize LLM processor.
        
        Args:
            api_key: Google API key
            model: Model name to use
            temperature: Temperature for generation
        """
        self.api_key = api_key or settings.gemini_api_key
        self.model = model or settings.llm_model
        self.temperature = temperature if temperature is not None else settings.temperature
        
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.client = ChatGoogleGenerativeAI(
                model=self.model,
                temperature=self.temperature,
                google_api_key=self.api_key
            )
        else:
            logger.warning("Gemini API key not configured")
            self.client = None
    
    def process_query(self, query: str, context: str = "") -> Optional[str]:
        """Process a query with optional context.
        
        Args:
            query: User query
            context: Additional context for the query
            
        Returns:
            Response string or None if failed
        """
        if not self.client:
            logger.error("LLM client not initialized")
            return None
        
        try:
            messages = []
            
            # Add system message
            system_msg = SystemMessage(content="""You are a helpful AI assistant. 
            Provide accurate, concise, and informative responses. 
            If you don't know something, say so clearly.""")
            messages.append(system_msg)
            
            # Add context if provided
            if context:
                messages.append(SystemMessage(content=f"Context:\n{context}"))
            
            # Add user query
            messages.append(HumanMessage(content=query))
            
            response = self.client.invoke(messages)
            
            logger.info(f"Processed query successfully")
            return response.content
            
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            return None
    
    def summarize_text(self, text: str) -> Optional[str]:
        """Summarize a given text.
        
        Args:
            text: Text to summarize
            
        Returns:
            Summary or None if failed
        """
        if not self.client:
            return None
        
        try:
            prompt = f"Please provide a concise summary of the following text:\n\n{text}"
            return self.process_query(prompt)
            
        except Exception as e:
            logger.error(f"Error summarizing text: {str(e)}")
            return None
    
    def extract_answer(self, query: str, documents: List[str]) -> Optional[str]:
        """Extract answer from documents for a query.
        
        Args:
            query: Query string
            documents: List of document chunks
            
        Returns:
            Answer or None if failed
        """
        if not self.client:
            return None
        
        try:
            context = "\n\n".join([f"Document {i+1}:\n{doc}" 
                                 for i, doc in enumerate(documents)])
            
            prompt = f"""Based on the following documents, answer the question.
            If the answer is not in the documents, say "The answer is not in the provided documents."
            
            Question: {query}
            
            Documents:
            {context}"""
            
            return self.process_query(prompt)
            
        except Exception as e:
            logger.error(f"Error extracting answer: {str(e)}")
            return None
    
    def decide_source(self, query: str) -> str:
        """Decide whether to use weather API or document search.
        
        Args:
            query: User query
            
        Returns:
            "weather" or "document"
        """
        if not self.client:
            return "document"
        
        try:
            decision_prompt = f"""Analyze this query and decide if it's asking about:
1. Weather information (temperature, humidity, wind, conditions, etc.)
2. Document information

Query: {query}

Respond with only one word: "weather" or "document"."""
            
            response = self.process_query(decision_prompt)
            
            if response and "weather" in response.lower():
                return "weather"
            return "document"
            
        except Exception as e:
            logger.error(f"Error deciding source: {str(e)}")
            return "document"
