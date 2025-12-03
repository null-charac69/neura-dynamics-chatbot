"""
Example LangSmith evaluation script.

This script assumes:
- LANGCHAIN_API_KEY, LANGCHAIN_TRACING_V2, and LANGCHAIN_PROJECT are set.
- The same environment variables as the main app (OpenAI, Qdrant, etc.).

It runs a small set of questions through the LangGraph app and uses
LangSmith's `evaluate` helper to score responses with an LLM-as-judge.
"""

from __future__ import annotations

from typing import Dict, Any, List

from langsmith import evaluate
from langsmith.schemas import Example

from .graph import run_query


def app_fn(inputs: Dict[str, Any]) -> Dict[str, Any]:
    """Wrapper used by LangSmith evaluate API."""
    question = inputs["question"]
    answer = run_query(question, thread_id="eval")
    return {"answer": answer}


def load_dataset() -> List[Example]:
    """Create a small in-memory dataset for demonstration.

    In a real project, you would define a dataset in the LangSmith UI and
    reference it by name here, but for this assignment an in-memory set
    is sufficient.
    """
    examples: List[Example] = [
        Example(
            inputs={"question": "What is the main topic discussed in the PDF?"},
            outputs={"answer": "A high-level summary of the main topic."},
        ),
        Example(
            inputs={"question": "What is the weather in Berlin right now?"},
            outputs={"answer": "A reasonable weather summary for Berlin."},
        ),
    ]
    return examples


def main() -> None:
    dataset = load_dataset()

    eval_results = evaluate(
        app_fn,
        data=dataset,
        evaluators=["cot_relevance"],  # simple relevance-based evaluation
        experiment_prefix="neura-dynamics-eval",
        metadata={"project": "neura-dynamics"},
    )

    # Print basic summary; for deeper inspection use the LangSmith UI.
    print("Evaluation completed.")
    print("Run URL:", getattr(eval_results, "run_url", "See LangSmith dashboard."))


if __name__ == "__main__":
    main()


