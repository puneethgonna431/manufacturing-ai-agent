from fastapi import APIRouter
from app.api.routes import inventory, production, quality, rag, agent

api_router = APIRouter()
api_router.include_router(inventory.router, prefix="/inventory", tags=["Inventory"])
api_router.include_router(production.router, prefix="/production", tags=["Production"])
api_router.include_router(quality.router, prefix="/quality", tags=["Quality"])
api_router.include_router(rag.router, prefix="/rag", tags=["RAG"])
api_router.include_router(agent.router, prefix="/agent", tags=["Agent"])
