from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.database import engine
from app.db.base import Base

from app.api.router import api_router

# Initialize database schema for Phase 1
Base.metadata.create_all(bind=engine)

import logging
from contextlib import asynccontextmanager
from app.agent.mcp_client import MCPClientManager

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up MCP client...")
    mcp_manager = MCPClientManager.get_instance()
    await mcp_manager.startup()

    yield

    # Shutdown
    logger.info("Shutting down MCP client...")
    await mcp_manager.shutdown()

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}

app.include_router(api_router, prefix=settings.API_V1_STR)
