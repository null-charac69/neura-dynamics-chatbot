"""Configuration module for the AI pipeline."""
import os
from typing import Optional
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Application settings."""
    
    # API Keys
    openweather_api_key: str = Field(default="", env="OPENWEATHER_API_KEY")
    gemini_api_key: str = Field(default="", env="GEMINI_API_KEY")
    langsmith_api_key: str = Field(default="", env="LANGSMITH_API_KEY")
    
    # LangSmith Configuration
    langsmith_project: str = Field(default="neura-dynamics", env="LANGSMITH_PROJECT")
    langsmith_enabled: bool = Field(default=True, env="LANGSMITH_ENABLED")
    
    # Qdrant Configuration
    qdrant_url: str = Field(default="http://localhost:6333", env="QDRANT_URL")
    qdrant_collection_name: str = Field(default="documents", env="QDRANT_COLLECTION_NAME")
    
    # LLM Configuration
    embedding_model: str = Field(default="models/embedding-001", env="EMBEDDING_MODEL")
    llm_model: str = Field(default="gemini-1.5-flash", env="LLM_MODEL")
    temperature: float = Field(default=0.7, env="TEMPERATURE")
    
    # Application Configuration
    chunk_size: int = Field(default=500, env="CHUNK_SIZE")
    chunk_overlap: int = Field(default=50, env="CHUNK_OVERLAP")
    top_k_retrieval: int = Field(default=3, env="TOP_K_RETRIEVAL")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
