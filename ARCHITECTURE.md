# Architecture Documentation

## System Architecture

### Overview Diagram

```
┌─────────────────────────────────────────────────────────┐
│                  Streamlit UI Layer                      │
│                   (app.py)                               │
└──────────────┬────────────────────────────────────────────┘
               │
┌──────────────▼────────────────────────────────────────────┐
│               LangGraph Agent Layer                       │
│                 (agent.py)                                │
│  ┌────────────────────────────────────────────────────┐   │
│  │  Agent Graph:                                       │   │
│  │  ├─ Decide Source Node                             │   │
│  │  ├─ Weather Fetch Node                             │   │
│  │  ├─ Document Search Node                           │   │
│  │  └─ LLM Process Node                               │   │
│  └────────────────────────────────────────────────────┘   │
└──────────────┬────────────────────────────────────────────┘
               │
    ┌──────────┼──────────┐
    │          │          │
┌───▼──┐  ┌───▼───┐  ┌───▼──────────┐
│      │  │       │  │              │
├──────┤  ├───────┤  ├──────────────┤
│LLM   │  │Embed  │  │Evaluation    │
│Layer │  │Layer  │  │Layer         │
└──────┘  └───────┘  └──────────────┘
    │          │          │
    │    ┌─────▼─────┐    │
    │    │ Qdrant    │    │
    │    │ Vector DB │    │
    │    └───────────┘    │
    │                      │
┌───▼──────┐  ┌──────────▼───┐
│Weather   │  │PDF Processor │
│Service   │  │& Chunking    │
└──────────┘  └──────────────┘
```

## Component Breakdown

### 1. UI Layer (`app.py`)

**Streamlit Application**
- Chat interface for user interactions
- PDF upload and processing
- Real-time metadata display
- Demo query buttons
- LangSmith evaluation metrics

**Key Features:**
- Session state management
- Caching for performance
- Custom CSS styling
- Interactive components

### 2. Agent Layer (`agent.py`)

**LangGraph State Machine**

```python
class AIAgent:
    # Graph Nodes:
    # 1. decide_source_node: Determines weather vs document
    # 2. fetch_weather_node: Calls OpenWeatherMap API
    # 3. search_documents_node: Queries vector database
    # 4. process_with_llm_node: Synthesizes response
    
    # Edges:
    # decide_source -> {weather_fetch | search_documents}
    # Both -> process_with_llm -> END
```

**State Flow:**

```
Initial State (query)
    │
    ▼
┌─────────────────────┐
│ Decide Source       │
│ (LLM decides)       │
└────────┬────────────┘
    │
    ├─ Weather Query
    │  │
    │  ▼
    │ ┌──────────────────┐
    │ │ Fetch Weather    │
    │ │ (API call)       │
    │ └────────┬─────────┘
    │          │
    │ Document Query
    │  │
    │  ▼
    │ ┌──────────────────┐
    │ │ Search Documents │
    │ │ (Vector search)  │
    │ └────────┬─────────┘
    │          │
    └──────┬───┘
           │
           ▼
    ┌──────────────────┐
    │ Process with LLM │
    │ (Gemini)         │
    └────────┬─────────┘
             │
             ▼
        Response + Metadata
```

### 3. LLM Layer (`llm_processor.py`)

**Google Gemini Integration**

```python
class LLMProcessor:
    # Methods:
    # - process_query(query, context) -> response
    # - decide_source(query) -> "weather"|"document"
    # - summarize_text(text) -> summary
    # - extract_answer(query, documents) -> answer
```

**Features:**
- System messages for consistent behavior
- Context injection for relevant answers
- Temperature control for creativity
- Error handling and logging

### 4. Embedding Layer (`embedding_service.py`)

**Two Components:**

#### A. EmbeddingManager
```python
class EmbeddingManager:
    # - generate_embeddings(texts) -> embeddings[]
    # - generate_single_embedding(text) -> embedding
    # Model: Google Gemini Embedding (768-dim)
```

#### B. VectorDatabase (Qdrant)
```python
class VectorDatabase:
    # - create_collection()
    # - store_documents(docs, embeddings)
    # - search(query_embedding, limit)
    # - clear_collection()
```

**Vector Search Flow:**

```
User Query
    │
    ▼
Generate Embedding
(Gemini embedding model)
    │
    ▼
Search Qdrant
(Cosine similarity)
    │
    ▼
Retrieve Top K Documents
(default: 3)
    │
    ▼
Return Results
```

### 5. Data Processing (`pdf_processor.py`)

**PDF Processing Pipeline:**

```
PDF File
    │
    ▼
Extract Text
(PyPDF2)
    │
    ▼
Chunk Text
(sliding window)
    │
    ▼
Generate Metadata
(chunk IDs, positions)
    │
    ▼
Chunked Documents
```

**Chunking Strategy:**
- Chunk size: 500 characters (configurable)
- Overlap: 50 characters (configurable)
- Preserves context between chunks

### 6. Weather Service (`weather_service.py`)

**Weather Integration:**

```
User Query
    │
    ▼
Parse City Name
    │
    ▼
Call OpenWeatherMap API
    │
    ▼
Extract Relevant Fields
    │
    ▼
Format Response
    │
    ▼
Return Weather Data
```

**Data Extracted:**
- Temperature (current, feels like)
- Humidity
- Pressure
- Wind speed
- Weather description
- Cloud coverage

### 7. Evaluation Layer (`langsmith_evaluator.py`)

**LangSmith Integration:**

```
Process Step
    │
    ▼
Log to LangSmith
    │
    ├─ Trace data
    ├─ Inputs/outputs
    ├─ Metrics
    └─ Errors
    │
    ▼
View in Dashboard
```

**Evaluation Types:**
1. **Response Evaluation**: Quality metrics
2. **Retrieval Evaluation**: Document relevance
3. **Weather Evaluation**: API success
4. **Report Export**: JSON export

## Data Structures

### PipelineState

```python
class PipelineState:
    query: str
    user_input: str
    decision: str  # "weather" or "document"
    weather_data: Optional[str]
    document_context: Optional[List[str]]
    llm_response: Optional[str]
    error: Optional[str]
```

### Document Chunk

```python
{
    "content": str,          # Text content
    "chunk_id": int,         # Unique ID
    "start_idx": int,        # Position in original
    "end_idx": int,          # End position
    "source": str            # PDF file path
}
```

### Embedding Vector

```python
# 768-dimensional vector from Google Gemini
embedding: List[float]  # size: 768
```

## Technology Stack

### Core Libraries

| Component | Technology | Purpose |
|-----------|-----------|---------|
| LLM | Google Gemini API | Language understanding & generation |
| Graph | LangGraph | Agentic workflow orchestration |
| Chain | LangChain | LLM interaction abstractions |
| Vector DB | Qdrant | Semantic search storage |
| Monitoring | LangSmith | LLM evaluation & tracing |
| PDF | PyPDF2 | Document extraction |
| UI | Streamlit | Web interface |
| Config | Pydantic | Type-safe configuration |

### Infrastructure

- **Python 3.9+**: Runtime
- **Docker**: Containerization
- **Docker Compose**: Multi-container orchestration
- **Qdrant**: Vector database (self-hosted or cloud)

## Configuration Management

```python
# src/config.py (Pydantic Settings)
Settings:
    ├─ API Keys
    │  ├─ openweather_api_key
    │  ├─ gemini_api_key
    │  └─ langsmith_api_key
    ├─ LLM Config
    │  ├─ llm_model: "gemini-1.5-flash"
    │  ├─ embedding_model: "models/embedding-001"
    │  └─ temperature: 0.7
    ├─ Vector DB
    │  ├─ qdrant_url
    │  └─ qdrant_collection_name
    └─ Processing
       ├─ chunk_size: 500
       ├─ chunk_overlap: 50
       └─ top_k_retrieval: 3
```

## Error Handling

### Graceful Degradation

```
Request
├─ Success: Return response
├─ API Error: Log & return error message
├─ Missing Config: Use defaults or skip
└─ Network Error: Return cached or fallback
```

### Logging

```
logs/
├─ pipeline.log      # Main application logs
├─ evaluation_report.json  # Evaluation metrics
└─ demo_evaluation_report.json  # Demo results
```

## Performance Considerations

### Optimization Strategies

1. **Caching**: Streamlit's @st.cache_resource
2. **Lazy Loading**: Load components on demand
3. **Batch Processing**: Process multiple queries together
4. **Vector Indexing**: Qdrant indexes for fast search
5. **Token Optimization**: Adjust chunk sizes

### Scalability

```
Single Machine
    ├─ Python app (single instance)
    ├─ Qdrant (single node)
    └─ APIs (external)

Scaled Setup
    ├─ Load balancer
    ├─ Multiple Python instances
    ├─ Qdrant cluster
    └─ API caching layer
```

## Testing Architecture

### Test Hierarchy

```
Unit Tests (test_*.py)
    ├─ test_weather_service.py
    ├─ test_pdf_processor.py
    ├─ test_embedding_service.py
    ├─ test_llm_processor.py
    ├─ test_agent.py
    └─ test_evaluator.py

Integration Tests (test_integration.py)
    ├─ Weather pipeline
    ├─ Document pipeline
    └─ Error handling
```

### Test Coverage

- Unit tests: Individual component functionality
- Integration tests: Component interactions
- Mock external APIs: Ensure isolation
- Error scenarios: Handle failures gracefully

## Deployment Architecture

### Docker Compose Stack

```yaml
Services:
├─ qdrant        # Vector database
│  └─ Port 6333
├─ app           # Streamlit UI
│  └─ Port 8501
└─ External
   ├─ Google APIs
   ├─ OpenWeatherMap API
   └─ LangSmith
```

### Cloud Deployment Options

1. **Heroku**: Streamlit deployment
2. **AWS**: ECS for containerization
3. **GCP**: Cloud Run for serverless
4. **Azure**: App Service for web apps
5. **DigitalOcean**: VPS with Docker

## Security Architecture

### API Key Management

```
.env (local, never committed)
    ├─ GEMINI_API_KEY
    ├─ OPENWEATHER_API_KEY
    └─ LANGSMITH_API_KEY

Environment Variables (production)
    └─ Passed via CI/CD
```

### Input Validation

- PDF validation before processing
- Query sanitization
- API response validation
- Error bounds checking

### Rate Limiting

```python
# Implement for production:
# - Per-user limits
# - Per-IP limits
# - API quota management
```

## Monitoring and Observability

### Metrics Tracked

1. **Performance**
   - Response latency
   - Token usage
   - Cache hit rates

2. **Quality**
   - Response completeness
   - Relevance scores
   - Error rates

3. **Usage**
   - Query volume
   - Popular queries
   - User sessions

### Logging Levels

```
DEBUG:   Detailed execution flow
INFO:    Key operations and decisions
WARNING: Recoverable issues
ERROR:   Failures and exceptions
```

## Future Enhancements

### Roadmap

1. **Multi-turn Conversations**: Chat history
2. **Custom Models**: Fine-tuned LLMs
3. **Advanced RAG**: Hybrid search, reranking
4. **Multi-language**: Support for other languages
5. **Real-time Collaboration**: Live document editing
6. **Analytics Dashboard**: Advanced metrics
7. **Cost Optimization**: Token usage analytics
8. **Mobile Support**: Responsive UI

---

For implementation details, see individual module documentation.
