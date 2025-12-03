import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv


load_dotenv()


@dataclass
class GeminiSettings:
    api_key: str
    model: str = "gemini-3-pro-preview"


@dataclass
class LangSmithSettings:
    api_key: str | None
    project: str | None
    tracing_v2: bool


@dataclass
class QdrantSettings:
    url: str
    api_key: str | None
    collection_name: str = "neura_dynamics_pdf"


@dataclass
class WeatherSettings:
    api_key: str
    base_url: str = "https://api.openweathermap.org/data/2.5/weather"
    units: str = "metric"


@dataclass
class AppSettings:
    gemini: GeminiSettings
    langsmith: LangSmithSettings
    qdrant: QdrantSettings
    weather: WeatherSettings
    pdf_path: str = "data/knowledge.pdf"


@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    """Load application settings from environment variables."""
    gemini_api_key = os.getenv("GOOGLE_API_KEY")
    if not gemini_api_key:
        raise RuntimeError("GOOGLE_API_KEY (Gemini) is required")

    weather_api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    if not weather_api_key:
        raise RuntimeError("OPENWEATHERMAP_API_KEY is required")

    qdrant_url = os.getenv("QDRANT_URL", "http://localhost:6333")

    return AppSettings(
        gemini=GeminiSettings(
            api_key=gemini_api_key,
            model=os.getenv("GEMINI_MODEL", "gemini-1.5-pro"),
        ),
        langsmith=LangSmithSettings(
            api_key=os.getenv("LANGCHAIN_API_KEY"),
            project=os.getenv("LANGCHAIN_PROJECT", "neura-dynamics"),
            tracing_v2=os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true",
        ),
        qdrant=QdrantSettings(
            url=qdrant_url,
            api_key=os.getenv("QDRANT_API_KEY") or None,
            collection_name=os.getenv("QDRANT_COLLECTION_NAME", "neura_dynamics_pdf"),
        ),
        weather=WeatherSettings(
            api_key=weather_api_key,
        ),
        pdf_path=os.getenv("PDF_PATH", "data/knowledge.pdf"),
    )


