from fastapi import APIRouter, HTTPException
from app.schemas.agent import AgentQueryRequest, AgentQueryResponse
from app.agent.orchestrator import AgentOrchestrator

router = APIRouter()

@router.post("/query", response_model=AgentQueryResponse)
async def agent_query(request: AgentQueryRequest):
    if not request.question or not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    orchestrator = AgentOrchestrator(mock_llm=False)
    return await orchestrator.execute(request.question)
