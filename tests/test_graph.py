from app.graph import build_app_graph


def test_router_routes_weather():
    app = build_app_graph()
    final = app.invoke({"messages": [{"role": "user", "content": "What is the weather in Berlin?"}]})
    assert final.get("route") == "weather"


def test_router_routes_pdf():
    app = build_app_graph()
    final = app.invoke({"messages": [{"role": "user", "content": "Please summarize the PDF document."}]})
    assert final.get("route") == "pdf_rag"


