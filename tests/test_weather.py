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
    # Monkeypatch upsert_documents to avoid hitting real Qdrant
    from app import vector_store

    called = {}

    def fake_upsert_documents(docs, collection_name=None):
        called["docs"] = docs
        return None

    monkeypatch.setattr(vector_store, "upsert_documents", fake_upsert_documents)

    summary = summarize_and_store_weather(
        "Berlin", {"weather": [{"description": "clear sky"}], "main": {"temp": 20}}
    )

    assert isinstance(summary, str)
    assert "Berlin" in called["docs"][0].metadata["city"]


