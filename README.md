# Neura Dynamics - AI Pipeline with LangChain, LangGraph, and LangSmith

## 📋 Overview

Neura Dynamics is a sophisticated AI pipeline that demonstrates the integration of multiple cutting-edge technologies:

- **LangChain**: For chain-of-thought reasoning and LLM interactions
- **LangGraph**: For building stateful, multi-step agentic workflows
- **Google Gemini**: As the primary Large Language Model
- **Qdrant**: For vector database storage and retrieval
- **LangSmith**: For LLM evaluation and monitoring
- **Streamlit**: For intuitive user interface

### Key Features

1. **Intelligent Decision Making**: The agent decides whether to fetch weather data or search documents
2. **Real-time Weather Integration**: Fetches current weather using OpenWeatherMap API
3. **RAG System**: Retrieval-Augmented Generation from PDF documents
4. **Vector Embeddings**: Google Gemini embeddings for semantic search
5. **LLM Monitoring**: Comprehensive evaluation through LangSmith
6. **Clean Architecture**: Modular, testable, production-ready code
7. **Interactive UI**: Streamlit-based chat interface

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Qdrant Server running (or use cloud instance)
- API Keys:
  - Google Gemini API key
  - OpenWeatherMap API key
  - LangSmith API key (optional but recommended)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/neura-dynamics.git
cd neura-dynamics
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your API keys
nano .env
```

5. **Start Qdrant (if not using cloud)**
```bash
docker run -p 6333:6333 qdrant/qdrant
```

6. **Run the application**
```bash
streamlit run app.py
```

The application will be available at `http://localhost:8501`

## 📁 Project Structure

```
neura-dynamics/
├── src/
│   ├── __init__.py
│   ├── config.py              # Configuration management
│   ├── weather_service.py     # OpenWeatherMap integration
│   ├── pdf_processor.py       # PDF extraction and chunking
│   ├── embedding_service.py   # Embeddings and vector DB
│   ├── llm_processor.py       # Gemini LLM wrapper
│   ├── agent.py               # LangGraph agent
│   └── langsmith_evaluator.py # Evaluation and monitoring
├── tests/
│   ├── __init__.py
│   ├── test_weather_service.py
│   ├── test_pdf_processor.py
│   ├── test_embedding_service.py
│   ├── test_llm_processor.py
│   ├── test_agent.py
│   └── test_evaluator.py
├── data/                      # Store PDF files here
├── logs/                      # Application logs
├── app.py                     # Streamlit UI
├── requirements.txt           # Python dependencies
├── .env.example              # Environment template
└── README.md                 # This file
```

## 🔧 Configuration

Edit `.env` file with your settings:

```env
# Required API Keys
OPENWEATHER_API_KEY=your_key
GEMINI_API_KEY=your_key
LANGSMITH_API_KEY=your_key

# Vector Database
QDRANT_URL=http://localhost:6333
QDRANT_COLLECTION_NAME=documents

# Model Configuration
LLM_MODEL=gemini-1.5-flash
EMBEDDING_MODEL=models/embedding-001
TEMPERATURE=0.7

# Processing
CHUNK_SIZE=500
CHUNK_OVERLAP=50
TOP_K_RETRIEVAL=3
```

## 💻 Usage

### 1. Web Interface

Start the Streamlit app:
```bash
streamlit run app.py
```

**Features:**
- Upload PDF documents
- Ask weather-related questions
- Query documents using natural language
- View metadata and evaluation metrics
- Demo queries for quick testing

### 2. Python API

```python
from src.agent import AIAgent

# Initialize agent
agent = AIAgent()

# Load a PDF
agent.load_pdf("path/to/document.pdf")

# Process a query
result = agent.process("What's the weather in London?")
print(result["llm_response"])
```

### 3. Command Line

```bash
python -c "
from src.agent import AIAgent
agent = AIAgent()
result = agent.process('What is AI?')
print(result['llm_response'])
"
```

## 🔄 Pipeline Architecture

### LangGraph Workflow

```
┌─────────────────┐
│ Decide Source   │
│ (Weather/Doc)   │
└────────┬────────┘
         │
    ┌────┴─────┐
    │           │
    ▼           ▼
┌─────────┐ ┌────────────────┐
│ Weather │ │ Search Documents
│ Fetch   │ │ (Vector DB)    │
└────┬────┘ └────────┬───────┘
     │               │
     └───────┬───────┘
             │
             ▼
      ┌─────────────────┐
      │ Process with    │
      │ LLM (Gemini)    │
      └────────┬────────┘
               │
               ▼
         ┌──────────┐
         │ Response │
         └──────────┘
```

### Data Flow

1. **Input**: User query
2. **Decision Node**: LLM decides between weather/document
3. **Fetch Node**: Get data from appropriate source
4. **Processing Node**: LLM synthesizes response
5. **Output**: Formatted response to user

## 🧪 Testing

### Run All Tests

```bash
pytest tests/ -v
```

### Run Specific Test

```bash
pytest tests/test_agent.py -v
```

### With Coverage

```bash
pytest tests/ --cov=src --cov-report=html
```

### Test Modules

- **test_weather_service.py**: Weather API integration
- **test_pdf_processor.py**: PDF extraction and chunking
- **test_embedding_service.py**: Embeddings and vector DB
- **test_llm_processor.py**: LLM interactions
- **test_agent.py**: Agent workflow
- **test_evaluator.py**: Evaluation metrics

## 📊 LangSmith Integration

### Setup

1. Create account at [smith.langchain.com](https://smith.langchain.com)
2. Create project "neura-dynamics"
3. Add API key to `.env`

### Monitoring

All LLM calls and evaluations are logged to LangSmith:
- Query processing traces
- Response quality metrics
- Retrieval performance
- Weather API calls
- Error tracking

### View Logs

1. Go to LangSmith dashboard
2. Select "neura-dynamics" project
3. View traces and metrics
4. Export evaluation reports

## 🗄️ Vector Database (Qdrant)

### Collection Structure

- **Name**: documents (configurable)
- **Vector Size**: 768 (Google Gemini embeddings)
- **Distance Metric**: Cosine similarity
- **Payload**: Document content, metadata

### Operations

```python
from src.embedding_service import VectorDatabase

db = VectorDatabase()
db.create_collection()

# Search
results = db.search(query_embedding, limit=5)
```

## 🤖 LLM Configuration

### Gemini Models

- **Generation**: gemini-1.5-flash (fast, efficient)
- **Embeddings**: models/embedding-001

### Temperature Settings

- `0.0`: Deterministic, consistent
- `0.7`: Balanced (default)
- `1.0`: Creative, diverse

## 📝 API Reference

### WeatherService

```python
from src.weather_service import WeatherService

service = WeatherService()
weather = service.get_weather("London")
formatted = service.format_weather_response(weather)
```

### PDFProcessor

```python
from src.pdf_processor import PDFProcessor

processor = PDFProcessor()
chunks = processor.load_document("document.pdf")
```

### EmbeddingManager

```python
from src.embedding_service import EmbeddingManager

manager = EmbeddingManager()
embeddings = manager.generate_embeddings(texts)
```

### LLMProcessor

```python
from src.llm_processor import LLMProcessor

processor = LLMProcessor()
response = processor.process_query("Question", context="Context")
```

### AIAgent

```python
from src.agent import AIAgent

agent = AIAgent()
agent.load_pdf("file.pdf")
result = agent.process("Query")
```

## 🐛 Troubleshooting

### Qdrant Connection Failed

```bash
# Start Qdrant locally
docker run -p 6333:6333 qdrant/qdrant
```

### API Key Errors

```bash
# Verify keys in .env
echo $GEMINI_API_KEY
```

### PDF Loading Issues

- Ensure PDF is not password-protected
- Check file path is correct
- Verify sufficient disk space

### Low Retrieval Quality

- Increase `TOP_K_RETRIEVAL` in config
- Improve PDF document quality
- Adjust `CHUNK_SIZE` and `CHUNK_OVERLAP`

## 📈 Performance Tips

1. **Caching**: Use Streamlit's @st.cache_resource
2. **Batch Processing**: Process multiple queries together
3. **Qdrant Optimization**: Use indices for large collections
4. **Token Optimization**: Adjust chunk sizes based on LLM limits

## 🔐 Security

- Store API keys in `.env` (never commit)
- Use environment variables
- Validate user inputs
- Rate limit API calls
- Sanitize PDF uploads

## 📚 Dependencies

Core libraries:
- **langchain**: LLM orchestration
- **langgraph**: Agent workflows
- **google-generativeai**: Gemini API
- **qdrant-client**: Vector database
- **streamlit**: Web UI
- **PyPDF2**: PDF processing
- **langsmith**: Evaluation and monitoring

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.

## 👨‍💻 Author

Created as part of an AI Engineering assignment to demonstrate:
- Clean code practices
- Advanced LLM patterns
- Vector database integration
- Agent-based workflows
- Testing and monitoring

## 🎓 Learning Resources

- [LangChain Documentation](https://python.langchain.com/)
- [LangGraph Guide](https://langchain-ai.github.io/langgraph/)
- [LangSmith](https://smith.langchain.com/)
- [Qdrant Docs](https://qdrant.tech/documentation/)
- [Google Gemini API](https://ai.google.dev/)

## 📞 Support

For issues or questions:
1. Check existing GitHub issues
2. Review troubleshooting section
3. Open a new issue with details
4. Contact the author

## ✅ Checklist for Production

- [ ] Set up Qdrant in production
- [ ] Configure LangSmith monitoring
- [ ] Set up logging and alerts
- [ ] Test with real-world PDFs
- [ ] Implement rate limiting
- [ ] Add authentication
- [ ] Deploy to cloud platform
- [ ] Set up CI/CD pipeline
- [ ] Monitor performance metrics
- [ ] Regular backups

## 🔄 Updates and Maintenance

- Regularly update dependencies: `pip install --upgrade -r requirements.txt`
- Monitor LangSmith for errors and performance issues
- Review and optimize vector database
- Update API keys before expiration
- Test new LLM models as they release

---

**Version**: 1.0.0  
**Last Updated**: December 2024  
**Status**: Production Ready ✅
