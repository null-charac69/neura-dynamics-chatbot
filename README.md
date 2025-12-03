## Neura Dynamics – LangGraph Weather & PDF RAG Agent

This project implements an **agentic AI pipeline** using **LangChain**, **LangGraph**, **Qdrant**, **LangSmith**, and **Streamlit**.

The agent can:

- **Fetch real-time weather** using the OpenWeatherMap API.
- **Answer questions from a PDF** using **RAG (Retrieval-Augmented Generation)** on a Qdrant vector store.
- **Decide** (via a LangGraph router node) whether to call the **weather API** or the **PDF RAG pipeline**.
- **Store embeddings** in Qdrant and **retrieve/summarize** answers.
- **Log and evaluate** LLM behavior via **LangSmith**.

### Prerequisites

- Python 3.10 or higher
- Docker (for running Qdrant locally)
- API Keys:
  - **Google Gemini API Key** ([Get one here](https://makersuite.google.com/app/apikey))
  - **OpenWeatherMap API Key** ([Get one here](https://openweathermap.org/api))
  - **LangSmith API Key** (Optional, [Get one here](https://smith.langchain.com/))

---

### 1. Project Structure

- **`app/config.py`** – Settings & environment configuration.
- **`app/llm.py`** – LLM & embeddings setup with LangChain / Google Gemini / LangSmith tracing.
- **`app/vector_store.py`** – Qdrant vector store helpers.
- **`app/pdf_rag.py`** – PDF loading, indexing to Qdrant, and RAG chain.
- **`app/weather.py`** – OpenWeatherMap API client.
- **`app/graph.py`** – LangGraph workflow (router, weather node, RAG node).
- **`app/types.py`** – Typed state and message models shared across the graph.
- **`app/eval_langsmith.py`** – Example LangSmith evaluation script.
- **`streamlit_app.py`** – Streamlit chat UI.
- **`tests/`** – Unit tests for API client, RAG logic, and graph routing.

---

### 2. Setup

#### 2.1. Clone and install

```bash
git clone <your-repo-url> neura-dynamics
cd neura-dynamics
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

#### 2.2. Required environment variables

Create a `.env` file in the project root (copy from `.env.example`):

```bash
# Google Gemini API (Required)
GOOGLE_API_KEY=your-google-api-key-here
GEMINI_MODEL=gemini-1.5-pro

# OpenWeatherMap API (Required)
OPENWEATHERMAP_API_KEY=your-openweathermap-api-key-here

# LangSmith (Optional but recommended)
LANGCHAIN_API_KEY=your-langsmith-api-key
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=neura-dynamics

# Qdrant Configuration
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=
QDRANT_COLLECTION_NAME=neura_dynamics_pdf

# PDF Path (Optional)
PDF_PATH=data/knowledge.pdf
```

You can also export these directly in your shell instead of using `.env`.

---

### 3. Running Qdrant

Run Qdrant locally using Docker:

```bash
docker run -p 6333:6333 -p 6334:6334 -v qdrant_storage:/qdrant/storage qdrant/qdrant
```

Ensure `QDRANT_URL` in `.env` matches the URL printed by Qdrant (usually `http://localhost:6333`).

---

### 4. Adding a PDF Knowledge Source

Place your PDF under `data/`:

```bash
mkdir -p data
cp path/to/your.pdf data/knowledge.pdf
```

Update the file path in `app/pdf_rag.py` if needed (default: `data/knowledge.pdf`).

On the first query that uses RAG, the system will:

- Load the PDF.
- Chunk it.
- Create embeddings with Google Gemini (`text-embedding-004`).
- Upsert them into **Qdrant**.

Subsequent RAG queries will reuse the existing collection.

---

### 5. Running the Streamlit UI

From the project root:

```bash
source .venv/bin/activate  # if not already active
streamlit run streamlit_app.py
```

Then open the displayed URL (e.g. `http://localhost:8501`) in your browser.

**Usage**

- Type natural language queries such as:
  - “What’s the weather in Berlin right now?”
  - “Summarize the key ideas in the PDF.”
- The **LangGraph router** decides whether to:
  - Call the **weather node**, or
  - Route to the **PDF RAG node**.

---

### 6. LangSmith Tracing & Evaluation

With `LANGCHAIN_TRACING_V2=true` and `LANGCHAIN_API_KEY` set:

- All LangChain / LangGraph runs are **logged to LangSmith** automatically.
- Open `https://smith.langchain.com` and select the `neura-dynamics` project.

#### 6.1. Manual evaluation script

`app/eval_langsmith.py` contains an example of how to:

- Load a small in-memory dataset of questions.
- Call the same agentic graph.
- Use `langsmith.evaluation.evaluate` to compare:
  - Model outputs vs. references.
  - Basic quality scores (e.g. correctness via LLM-as-judge).

Run:

```bash
python -m app.eval_langsmith
```

Check LangSmith for the run and metrics; record screenshots / Loom video as requested.

---

### 7. Running Tests

```bash
pytest
```

The tests focus on:

- **Weather API client** behavior (with HTTP mocked).
- **RAG retrieval / summarization pipeline** behavior (using small documents / fake LLMs).
- **LangGraph router** decision logic (ensuring weather vs. RAG routing is correct).

External calls (Gemini API, Qdrant, HTTP) are either mocked or abstracted to keep tests fast and deterministic.

---

### 8. Implementation Notes

- **LangGraph**
  - Graph state carries: `messages`, `route`, `tool_result`, and metadata.
  - Router node inspects the latest user message and decides `"weather"` vs `"pdf_rag"`.
  - Weather node calls OpenWeatherMap, summarizes via LLM, and stores a short summary in Qdrant.
  - PDF RAG node performs retrieval and answer generation using LangChain’s RAG patterns.

- **Qdrant / Embeddings**
  - Uses `GoogleGenerativeAIEmbeddings` (Gemini `text-embedding-004`) and `langchain-qdrant`.
  - Weather summaries and PDF chunks are stored in **separate namespaces** via metadata to avoid cross-contamination.

- **LangSmith**
  - All LLM calls are instrumented via LangChain.
  - Evaluation script shows how to run dataset-level evaluation.

---

### 9. Extending the Project

- Add more tools (e.g., news, stock prices, or other APIs) and extend the router.
- Support multiple PDFs and collections.
- Add authentication and per-user session storage to the Streamlit app.

---

### 10. Assignment Deliverables Mapping

- **LangGraph + LangChain**: Implemented in `app/graph.py`, `app/llm.py`, `app/pdf_rag.py`, `app/weather.py`.
- **Decision node**: Router node in `app/graph.py`.
- **Vector DB (Qdrant)**: Implemented in `app/vector_store.py`.
- **RAG**: Implemented in `app/pdf_rag.py`.
- **LangSmith evaluation**: Tracing + `app/eval_langsmith.py`.
- **Tests**: Under `tests/`.
- **Streamlit UI**: `streamlit_app.py`.
- **Docs**: This `README.md`.


