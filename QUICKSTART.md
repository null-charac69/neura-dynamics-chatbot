# Quick Start Guide

## ⚡ 5-Minute Setup

### 1. Prerequisites
- Python 3.9+
- Git
- Docker (optional, for Qdrant)
- API Keys (get free ones):
  - Google Gemini: [ai.google.dev](https://ai.google.dev)
  - OpenWeatherMap: [openweathermap.org](https://openweathermap.org/api)
  - LangSmith (optional): [smith.langchain.com](https://smith.langchain.com)

### 2. Clone & Setup (2 minutes)

```bash
# Clone repository
git clone https://github.com/yourusername/neura-dynamics.git
cd neura-dynamics

# Run setup script
# On Linux/Mac:
bash setup.sh

# On Windows:
setup.bat
```

### 3. Configure (1 minute)

```bash
# Edit .env file
nano .env
```

Add your API keys:
```env
GEMINI_API_KEY=your_key_here
OPENWEATHER_API_KEY=your_key_here
LANGSMITH_API_KEY=your_key_here (optional)
```

### 4. Start Services (1 minute)

```bash
# Terminal 1: Start Qdrant
docker-compose up -d

# Terminal 2: Activate environment and run app
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
streamlit run app.py
```

### 5. Open Browser (immediate)

```
http://localhost:8501
```

## 🎯 Try These First

### Upload a Document
1. Click "Upload PDF" in sidebar
2. Select a PDF file
3. Click "Load PDF"
4. Ask questions about it!

### Weather Queries
Try asking:
- "What's the weather in London?"
- "Tell me about Tokyo weather"
- "Is it raining in Paris?"

### Document Queries
After uploading a PDF:
- "Summarize this document"
- "What are the main points?"
- "What technologies are mentioned?"

## 📊 View LangSmith Results

1. Go to [smith.langchain.com](https://smith.langchain.com)
2. Select "neura-dynamics" project
3. View all traces and metrics in real-time

## 🧪 Run Tests

```bash
pytest tests/ -v
```

## 🎬 Run Demo

```bash
python demo.py data/sample_document.pdf
```

## 🐛 Common Issues

### "Connection refused" - Qdrant not running
```bash
docker-compose up -d
```

### "API key not found" - Missing .env
```bash
cp .env.example .env
# Edit .env with your keys
```

### "ModuleNotFoundError" - Dependencies not installed
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## 📚 Next Steps

1. Read [README.md](README.md) for detailed documentation
2. Check [LANGSMITH_GUIDE.md](LANGSMITH_GUIDE.md) for monitoring setup
3. Explore the code in `src/` directory
4. Run tests and demo scripts

## 💡 Pro Tips

- Keep `.env` in `.gitignore` (never commit API keys!)
- Use `docker-compose up -d` to run Qdrant in background
- Check `logs/` folder for application logs
- Monitor LangSmith dashboard in real-time while testing

## 🚀 Deployment

Once tested locally:

```bash
# Build Docker image
docker build -t neura-dynamics .

# Run container
docker run -p 8501:8501 neura-dynamics
```

## 📞 Help

- Check [README.md](README.md) troubleshooting section
- Review test files for usage examples
- Check logs in `logs/` folder

---

Enjoy exploring Neura Dynamics! 🎉
