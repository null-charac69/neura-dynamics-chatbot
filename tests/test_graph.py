from app.graph import build_app_graph


def test_router_routes_weather():
    app = build_app_graph()
    config = {"configurable": {"thread_id": "test-weather"}}
    final = app.invoke(
        {"messages": [{"role": "user", "content": "What is the weather in Berlin?"}]},
        config=config,
    )
    assert final.get("route") == "weather"


def test_router_routes_pdf():
    app = build_app_graph()
    config = {"configurable": {"thread_id": "test-pdf"}}
    final = app.invoke(
        {"messages": [{"role": "user", "content": "Please summarize the PDF document."}]},
        config=config,
    )
    assert final.get("route") == "pdf_rag"


