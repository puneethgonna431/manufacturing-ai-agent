from fastapi import APIRouter, HTTPException, Depends
from app.schemas.rag import RAGQueryRequest, RAGQueryResponse, RAGStatusResponse, SourceChunk
from app.services.rag_service import RAGService

router = APIRouter()

def get_rag_service():
    return RAGService()

@router.post("/query", response_model=RAGQueryResponse)
def rag_query(request: RAGQueryRequest, rag_service: RAGService = Depends(get_rag_service)):
    if not request.question or not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    answer, sources = rag_service.query(request.question, request.top_k)

    formatted_sources = [
        SourceChunk(
            document=src.get("document", "unknown"),
            chunk_index=src.get("chunk_index", 0),
            similarity_score=src.get("similarity_score", 0.0)
        )
        for src in sources
    ]

    return RAGQueryResponse(
        answer=answer,
        sources=formatted_sources
    )

@router.get("/status", response_model=RAGStatusResponse)
def rag_status(rag_service: RAGService = Depends(get_rag_service)):
    status_data = rag_service.get_status()
    return RAGStatusResponse(**status_data)
