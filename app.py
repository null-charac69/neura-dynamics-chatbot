"""Streamlit UI for the AI pipeline."""
import streamlit as st
import os
import json
from datetime import datetime
from pathlib import Path
from src.agent import AIAgent
from src.langsmith_evaluator import LangSmithEvaluator
from src.config import settings

# Page configuration
st.set_page_config(
    page_title="Neura Dynamics - AI Pipeline",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        padding: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
        font-size: 1.1rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196F3;
    }
    .assistant-message {
        background-color: #f3e5f5;
        border-left: 4px solid #9c27b0;
    }
    .error-message {
        background-color: #ffebee;
        border-left: 4px solid #f44336;
    }
    .info-message {
        background-color: #e8f5e9;
        border-left: 4px solid #4caf50;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def initialize_agent():
    """Initialize the AI agent."""
    return AIAgent()


@st.cache_resource
def initialize_evaluator():
    """Initialize LangSmith evaluator."""
    return LangSmithEvaluator()


def display_chat_message(role: str, content: str):
    """Display a chat message."""
    if role == "user":
        st.markdown(f'<div class="chat-message user-message"><b>You:</b> {content}</div>', 
                   unsafe_allow_html=True)
    elif role == "assistant":
        st.markdown(f'<div class="chat-message assistant-message"><b>Assistant:</b> {content}</div>', 
                   unsafe_allow_html=True)
    elif role == "error":
        st.markdown(f'<div class="chat-message error-message"><b>Error:</b> {content}</div>', 
                   unsafe_allow_html=True)


def main():
    """Main Streamlit app."""
    
    # Header
    st.title("🤖 Neura Dynamics - AI Pipeline")
    st.markdown("*An intelligent pipeline combining weather data, document retrieval, and LLM processing*")
    
    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    if "agent" not in st.session_state:
        st.session_state.agent = initialize_agent()
    
    if "evaluator" not in st.session_state:
        st.session_state.evaluator = initialize_evaluator()
    
    if "pdf_loaded" not in st.session_state:
        st.session_state.pdf_loaded = False
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # PDF Upload
        st.subheader("📄 Document Management")
        pdf_file = st.file_uploader("Upload PDF", type="pdf")
        
        if pdf_file is not None:
            pdf_path = f"data/{pdf_file.name}"
            
            # Create data directory if it doesn't exist
            os.makedirs("data", exist_ok=True)
            
            # Save PDF
            with open(pdf_path, "wb") as f:
                f.write(pdf_file.getbuffer())
            
            if st.button("📥 Load PDF", key="load_pdf"):
                with st.spinner("Loading PDF..."):
                    success = st.session_state.agent.load_pdf(pdf_path)
                    if success:
                        st.session_state.pdf_loaded = True
                        st.success("✅ PDF loaded successfully!")
                    else:
                        st.error("❌ Failed to load PDF")
        
        if st.session_state.pdf_loaded:
            st.info("✅ PDF is loaded and indexed")
        else:
            st.warning("⚠️ No PDF loaded. Document queries will return limited results.")
        
        # Configuration Display
        st.subheader("🔧 System Configuration")
        with st.expander("View Configuration"):
            st.json({
                "llm_model": settings.llm_model,
                "embedding_model": settings.embedding_model,
                "temperature": settings.temperature,
                "chunk_size": settings.chunk_size,
                "top_k_retrieval": settings.top_k_retrieval,
                "qdrant_url": settings.qdrant_url,
                "langsmith_enabled": settings.langsmith_enabled,
            })
        
        # Clear chat
        if st.button("🗑️ Clear Chat History"):
            st.session_state.messages = []
            st.rerun()
    
    # Main chat interface
    st.subheader("💬 Chat Interface")
    
    # Display chat history
    for message in st.session_state.messages:
        display_chat_message(message["role"], message["content"])
    
    # User input
    user_input = st.text_input(
        "Ask a question (weather-related or about the document):",
        placeholder="e.g., 'What's the weather in London?' or 'Summarize the document'",
        key="user_input"
    )
    
    if user_input:
        # Add user message to history
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })
        
        # Process query
        with st.spinner("Processing..."):
            result = st.session_state.agent.process(user_input)
            
            # Evaluate response
            evaluation = st.session_state.evaluator.evaluate_llm_response(
                query=user_input,
                response=result.get("llm_response", ""),
                context="\n".join(result.get("document_context", [])) if result.get("document_context") else (result.get("weather_data") or "")
            )
            
            # Extract response
            response = result.get("llm_response", "")
            error = result.get("error")
            decision = result.get("decision", "")
            
            if error:
                display_chat_message("error", error)
                st.session_state.messages.append({
                    "role": "error",
                    "content": error
                })
            else:
                if response:
                    display_chat_message("assistant", response)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response
                    })
                else:
                    error_msg = "Could not generate response"
                    display_chat_message("error", error_msg)
                    st.session_state.messages.append({
                        "role": "error",
                        "content": error_msg
                    })
            
            # Show metadata
            with st.expander("📊 Response Metadata"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Decision", decision)
                    st.metric("Response Length", len(response) if response else 0)
                
                with col2:
                    if result.get("weather_data"):
                        st.metric("Data Source", "Weather API ☁️")
                    elif result.get("document_context"):
                        st.metric("Data Source", f"Documents ({len(result.get('document_context', []))} chunks)")
                    else:
                        st.metric("Data Source", "None")
                
                st.json(evaluation)
        
        # Force rerun to clear input
        st.rerun()
    
    # Demo section
    st.divider()
    st.subheader("🎯 Demo Queries")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🌤️ Weather Query", key="weather_demo"):
            st.session_state.user_input = "What's the weather in Paris?"
            st.rerun()
        
        if st.button("📚 Document Query", key="doc_demo"):
            st.session_state.user_input = "Summarize the document"
            st.rerun()
    
    with col2:
        if st.button("🌡️ Weather Comparison", key="weather_comp"):
            st.session_state.user_input = "Compare weather between London and New York"
            st.rerun()
        
        if st.button("🔍 Search Document", key="search_doc"):
            st.session_state.user_input = "What are the main points in the document?"
            st.rerun()
    
    # Footer
    st.divider()
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.caption("🚀 Powered by LangChain & LangGraph")
    
    with col2:
        st.caption("🗄️ Vector DB: Qdrant")
    
    with col3:
        st.caption("📊 Monitoring: LangSmith")


if __name__ == "__main__":
    main()
