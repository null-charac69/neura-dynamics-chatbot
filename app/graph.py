from __future__ import annotations

from typing import TypedDict, Literal, Dict, Any

from langgraph.graph import END, StateGraph
from langgraph.checkpoint.memory import MemorySaver

from .pdf_rag import answer_pdf_question
from .weather import WeatherClient, WeatherQuery, summarize_and_store_weather
from .types import Message


class GraphState(TypedDict, total=False):
    messages: list[dict]
    route: Literal["weather", "pdf_rag", "unknown"]
    tool_result: str
    metadata: Dict[str, Any]


def _get_latest_user_message(state: GraphState) -> str:
    for msg in reversed(state.get("messages", [])):
        if msg.get("role") == "user":
            return msg.get("content", "")
    return ""


def router_node(state: GraphState) -> GraphState:
    """Decide whether to call weather API or PDF RAG based on user query."""
    user_msg = _get_latest_user_message(state).lower()
    route: Literal["weather", "pdf_rag", "unknown"]

    weather_keywords = ["weather", "temperature", "forecast"]
    pdf_keywords = ["pdf", "document", "from the file", "from the pdf"]

    if any(k in user_msg for k in weather_keywords):
        route = "weather"
    elif any(k in user_msg for k in pdf_keywords):
        route = "pdf_rag"
    else:
        # Simple heuristic: if user mentions a city-like phrase, assume weather
        if " in " in user_msg and "weather" in user_msg:
            route = "weather"
        else:
            # Default to PDF RAG if unsure
            route = "pdf_rag"

    state["route"] = route
    return state


def weather_node(state: GraphState) -> GraphState:
    """Call the weather API and summarize the result."""
    user_msg = _get_latest_user_message(state)

    # Very naive city extraction: look for "in <city>"
    city = "London"
    if " in " in user_msg.lower():
        try:
            city = user_msg.split(" in ", 1)[1].split("?")[0].strip()
        except Exception:
            city = "London"

    client = WeatherClient()
    raw = client.fetch_weather(WeatherQuery(city=city))
    summary = summarize_and_store_weather(city, raw)

    state["tool_result"] = summary
    state.setdefault("messages", []).append(
        {"role": "assistant", "content": summary}
    )
    return state


def pdf_rag_node(state: GraphState) -> GraphState:
    """Use the PDF RAG pipeline to answer the question."""
    question = _get_latest_user_message(state)
    answer = answer_pdf_question(question)
    state["tool_result"] = answer
    state.setdefault("messages", []).append(
        {"role": "assistant", "content": answer}
    )
    return state


def router_edge(state: GraphState) -> Literal["weather_node", "pdf_rag_node"]:
    route = state.get("route", "pdf_rag")
    if route == "weather":
        return "weather_node"
    return "pdf_rag_node"


def build_app_graph():
    """Build and return the LangGraph app."""
    graph = StateGraph(GraphState)

    graph.add_node("router", router_node)
    graph.add_node("weather_node", weather_node)
    graph.add_node("pdf_rag_node", pdf_rag_node)

    graph.set_entry_point("router")
    graph.add_conditional_edges("router", router_edge)

    graph.add_edge("weather_node", END)
    graph.add_edge("pdf_rag_node", END)

    memory = MemorySaver()
    app = graph.compile(checkpointer=memory)
    return app


def run_query(message: str, thread_id: str = "default") -> str:
    """Convenience wrapper to run a query through the graph and return the answer text."""
    app = build_app_graph()
    config = {"configurable": {"thread_id": thread_id}}
    final_state = app.invoke(
        {"messages": [{"role": "user", "content": message}]},
        config=config,
    )
    tool_result = final_state.get("tool_result")
    if isinstance(tool_result, str):
        return tool_result
    messages = final_state.get("messages", [])
    if messages:
        return messages[-1].get("content", "")
    return ""


