from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

import requests

from .config import get_settings
from .llm import get_chat_model
from .vector_store import upsert_documents
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


@dataclass
class WeatherQuery:
    city: str
    units: str | None = None


class WeatherClient:
    """Simple client for the OpenWeatherMap current weather API."""

    def __init__(self) -> None:
        self.settings = get_settings().weather

    def fetch_weather(self, query: WeatherQuery) -> Dict[str, Any]:
        params = {
            "q": query.city,
            "appid": self.settings.api_key,
            "units": query.units or self.settings.units,
        }
        resp = requests.get(self.settings.base_url, params=params, timeout=10)
        resp.raise_for_status()
        return resp.json()


def summarize_and_store_weather(city: str, raw_weather: Dict[str, Any]) -> str:
    """Use the LLM to summarize weather and store the summary in Qdrant."""
    prompt = ChatPromptTemplate.from_template(
        "Summarize the following weather JSON for a user in simple terms.\n\n"
        "City: {city}\n"
        "Weather JSON:```json\n{weather_json}\n```\n"
    )
    chain = prompt | get_chat_model() | StrOutputParser()
    summary = chain.invoke({"city": city, "weather_json": raw_weather})

    # Store summary in Qdrant as a short document
    doc = Document(
        page_content=summary,
        metadata={"source_type": "weather", "city": city},
    )
    upsert_documents([doc])
    return summary


