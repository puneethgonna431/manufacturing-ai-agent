from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class AgentQueryRequest(BaseModel):
    question: str = Field(..., description="The user's question for the AI Agent.")

class AgentMetadata(BaseModel):
    iterations: int
    tool_calls: int
    execution_time_ms: int
    status: str
    total_tokens: Optional[int] = None
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None

class SourceChunk(BaseModel):
    document: str
    chunk_index: int
    similarity_score: float

class AgentQueryResponse(BaseModel):
    answer: str
    tools_used: List[str]
    sources: List[SourceChunk]
    metadata: AgentMetadata

class ToolResult(BaseModel):
    success: bool
    tool_name: str
    data: Optional[Any] = None
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
