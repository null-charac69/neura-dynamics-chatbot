import json

import pytest
import responses

from app.weather import WeatherClient, WeatherQuery, summarize_and_store_weather


@responses.activate
def test_weather_client_fetch_weather_success(monkeypatch):
    client = WeatherClient()

    url = client.settings.base_url
    responses.add(
        responses.GET,
        url,
        json={"weather": [{"description": "clear sky"}], "main": {"temp": 20}},
        status=200,
    )

    data = client.fetch_weather(WeatherQuery(city="Berlin"))
    assert data["main"]["temp"] == 20


def test_summarize_and_store_weather(monkeypatch):
    # Monkeypatch upsert_documents and chain to avoid hitting real APIs
    from app.weather import ChatPromptTemplate, summarize_and_store_weather
    from unittest.mock import MagicMock

    called = {}

    def fake_upsert_documents(docs, collection_name=None):
        # Store the docs list that was passed
        called["docs"] = list(docs) if hasattr(docs, "__iter__") else [docs]
        # Return a mock vector store
        return MagicMock()

    # Create a mock chain that returns our fake summary
    mock_chain = MagicMock()
    mock_chain.invoke.return_value = "The weather in Berlin is clear sky with temperature around 20°C."

    # Mock ChatPromptTemplate.from_template to return a mock that pipes correctly
    def mock_from_template(template):
        mock_prompt = MagicMock()
        # When piped with get_chat_model(), return something that pipes to StrOutputParser
        mock_intermediate = MagicMock()
        mock_intermediate.__or__ = lambda self, other: mock_chain
        mock_prompt.__or__ = lambda self, other: mock_intermediate
        return mock_prompt

    # Patch both the vector_store module and the weather module's import
    monkeypatch.setattr("app.vector_store.upsert_documents", fake_upsert_documents)
    monkeypatch.setattr("app.weather.upsert_documents", fake_upsert_documents)
    monkeypatch.setattr(ChatPromptTemplate, "from_template", staticmethod(mock_from_template))

    summary = summarize_and_store_weather(
        "Berlin", {"weather": [{"description": "clear sky"}], "main": {"temp": 20}}
    )

    assert isinstance(summary, str)
    assert "docs" in called
    assert len(called["docs"]) > 0
    assert "Berlin" in called["docs"][0].metadata["city"]


