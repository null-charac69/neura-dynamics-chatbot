from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Literal, Optional


RouteType = Literal["weather", "pdf_rag", "unknown"]


@dataclass
class Message:
    role: Literal["user", "assistant", "system"]
    content: str


@dataclass
class GraphState:
    messages: List[Message] = field(default_factory=list)
    route: RouteType | None = None
    tool_result: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


