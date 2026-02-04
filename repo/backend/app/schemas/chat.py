from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel


class Citation(BaseModel):
    source: str
    meta: Dict[str, Any] = {}
    snippet: str
    score: Optional[float] = None


class Trace(BaseModel):
    mode: Literal["llm", "rag", "agent", "structured"]
    used_rag: bool = False
    used_tools: bool = False
    tokens: Optional[int] = None


class ChatParams(BaseModel):
    temperature: float = 0.7
    top_p: float = 1.0
    max_tokens: Optional[int] = None
    system_prompt: Optional[str] = None
    rag_enabled: bool = False
    top_k: int = 4
    score_threshold: float = 0.0
    hyde: bool = False
    tools_enabled: bool = False
    show_citations: bool = True
    structured_enabled: bool = False


class ChatRequest(BaseModel):
    session_id: str
    message: str
    mode: Literal["llm", "rag", "agent", "structured"] = "llm"
    params: ChatParams = ChatParams()


class ChatResponse(BaseModel):
    answer: str
    citations: Optional[List[Citation]] = None
    trace: Optional[Trace] = None
    structured: Optional[Dict[str, Any]] = None


class BIIntent(BaseModel):
    metrics: List[str] = []
    dimensions: List[str] = []
    filters: Dict[str, Any] = {}
    time_range: Optional[str] = None
