from pydantic import BaseModel, Field
from typing import List, Optional

class RAGQueryRequest(BaseModel):
    question: str = Field(..., description="The user's question to answer using the RAG knowledge base.")
    top_k: Optional[int] = Field(None, ge=1, le=20, description="Number of relevant document chunks to retrieve.")

class SourceChunk(BaseModel):
    document: str
    chunk_index: int
    similarity_score: float

class RAGQueryResponse(BaseModel):
    answer: str
    sources: List[SourceChunk]

class RAGStatusResponse(BaseModel):
    documents: Optional[int] = None
    chunks: int
    embedding_model: str
    status: str
