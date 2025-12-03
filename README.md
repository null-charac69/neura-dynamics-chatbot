# Neura Dynamics – LangGraph Weather & PDF RAG Agent

A simple AI agent that can fetch weather data and answer questions from PDFs. Built with LangChain, LangGraph, Qdrant, and Streamlit. The agent automatically decides whether you're asking about weather or something from the PDF, then routes your query accordingly.

## What it does

- **Weather queries**: Ask about the weather in any city and it fetches real-time data from OpenWeatherMap
- **PDF Q&A**: Upload a PDF and ask questions about its content using RAG
- **Smart routing**: The LangGraph router figures out what you want and calls the right tool
- **Vector storage**: Stores embeddings in Qdrant for fast retrieval
- **LangSmith integration**: Optional tracing and evaluation of LLM responses

## What you'll need

- Python 3.10+ (I used 3.12, but 3.10 should work fine)
- Docker (for running Qdrant locally - you can use Qdrant Cloud too)
- API keys:
  - Google Gemini API key - [get one here](https://makersuite.google.com/app/apikey) (free tier is usually enough)
  - OpenWeatherMap API key - [sign up here](https://openweathermap.org/api) (free tier works)
  - LangSmith API key - [optional but useful](https://smith.langchain.com/) for debugging

## Quick start

### 1. Clone and set up

```bash
git clone <your-repo-url> neura-dynamics
cd neura-dynamics
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment variables

Copy `.env.example` to `.env` and fill in your keys:

```bash
cp .env.example .env
```

Then edit `.env` with your actual API keys. The important ones are:
- `GOOGLE_API_KEY` - your Gemini API key
- `OPENWEATHERMAP_API_KEY` - your weather API key
- `LANGCHAIN_API_KEY` - optional, but helps with debugging

You can also just export these in your shell if you prefer.

### 3. Start Qdrant

If you're running Qdrant locally (recommended for testing):

```bash
docker run -p 6333:6333 -p 6334:6334 -v qdrant_storage:/qdrant/storage qdrant/qdrant
```

This starts Qdrant on port 6333. Make sure your `.env` has `QDRANT_URL=http://localhost:6333`.

If you're using Qdrant Cloud, just update the `QDRANT_URL` and `QDRANT_API_KEY` in your `.env` file.

### 4. Add a PDF (optional)

Put your PDF file in the `data/` folder:

```bash
mkdir -p data
cp /path/to/your/document.pdf data/knowledge.pdf
```

The first time you ask a PDF question, it'll automatically:
- Load and chunk the PDF
- Generate embeddings using Gemini
- Store everything in Qdrant

This might take a minute or two depending on PDF size. After that, queries are fast since everything's already indexed.

### 5. Run the app

```bash
streamlit run streamlit_app.py
```

Open the URL it shows (usually `http://localhost:8501`) and start chatting!

Try asking:
- "What's the weather like in Tokyo?"
- "What are the main points in the PDF?"
- "Tell me about the weather in London and also summarize chapter 3"

The router will figure out what you need and call the right tool.

## How it works

The project is organized into a few main parts:

- `app/graph.py` - The LangGraph workflow that routes queries and orchestrates everything
- `app/weather.py` - Handles OpenWeatherMap API calls and weather summaries
- `app/pdf_rag.py` - Loads PDFs, chunks them, and builds the RAG chain
- `app/vector_store.py` - Manages Qdrant collections and document storage
- `app/llm.py` - Sets up Gemini models and embeddings
- `app/config.py` - Configuration management
- `streamlit_app.py` - The chat UI

The router in `graph.py` uses a simple LLM call to decide whether your question is about weather or the PDF. It's not perfect, but works pretty well for most cases.

## LangSmith tracing

If you set `LANGCHAIN_TRACING_V2=true` and add your LangSmith API key, all LLM calls get logged automatically. Super useful for debugging and seeing what the model is actually doing.

Check out `app/eval_langsmith.py` for an example of how to run evaluations. You can run it with:

```bash
python -m app.eval_langsmith
```

Then head over to [smith.langchain.com](https://smith.langchain.com) to see the results.

## Testing

Run the test suite:

```bash
pytest
```

The tests mock external APIs so they run fast and don't hit rate limits. They cover:
- Weather API client behavior
- PDF chunking and RAG chain building
- Router decision logic

## Troubleshooting

**Qdrant connection errors**: Make sure Docker is running and Qdrant is accessible at the URL in your `.env`. If you see 404 errors about collections not existing, that's normal - the collection gets created automatically on first use.

**Gemini API errors**: Check that your API key is correct and you have credits/quota available. Sometimes the model name might not be available - try `gemini-pro` instead of `gemini-1.5-pro` if you get model not found errors.

**PDF not loading**: Make sure the file exists at the path specified in `PDF_PATH` (defaults to `data/knowledge.pdf`). The PDF loader can be picky about file formats sometimes.

**Embeddings taking forever**: Large PDFs can take a while to process. The first run creates all the embeddings, but subsequent queries reuse the stored vectors.

## Extending the project

Some ideas if you want to build on this:

- Add more tools (news APIs, stock prices, etc.) and extend the router
- Support multiple PDFs with separate collections
- Add user authentication to the Streamlit app
- Implement conversation memory so it remembers context
- Add more sophisticated routing logic

## Technical details

- **Embeddings**: Uses Gemini's `text-embedding-004` model
- **LLM**: Gemini Pro (configurable via `GEMINI_MODEL` env var)
- **Vector DB**: Qdrant with cosine similarity search
- **Chunking**: Recursive character splitter with 1000 char chunks and 200 char overlap

Weather summaries and PDF chunks are stored in the same collection but tagged with metadata so they don't interfere with each other.

## License

MIT License - feel free to use this however you want.

## Notes

This was built as a demonstration project for LangGraph, LangChain, and RAG patterns. The code is structured to be modular and easy to extend. If you run into issues or have questions, feel free to open an issue or submit a PR!
