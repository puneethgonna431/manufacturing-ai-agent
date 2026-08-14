# Manufacturing Intelligence AI Agent

## Project Overview
The Manufacturing Intelligence AI Agent is an end-to-end intelligent backend system designed to assist manufacturing operations. It leverages local large language models (LLMs) to reason about current factory conditions, interact directly with operational databases, retrieve manufacturing standards, and answer complex operational queries safely and securely.

## Key Features
- **Intelligent Orchestration**: Processes natural language queries to autonomously select and execute appropriate tools.
- **RAG-based Knowledge Retrieval**: Vector-based semantic search over manufacturing documentation (SOPs, safety guidelines, policies).
- **Direct Database Integration**: Context-aware queries against live PostgreSQL inventory and production tables.
- **Robust Security**: Built-in protections against prompt injection and fallback handlers for insufficient evidence.
- **Local Privacy**: Fully local AI execution via Ollama (`llama3.1:8b`).

## Architecture
The system consists of three main architectural pillars:
1. **Agent Orchestrator (`AgentOrchestrator`)**: The central brain that receives user queries, coordinates with the LLM for tool selection, manages conversational iterations, and synthesizes final answers.
2. **Model Context Protocol (MCP)**: Provides structured, real-time access to the PostgreSQL database for inventory and machine status tracking.
3. **Retrieval-Augmented Generation (RAG)**: Uses ChromaDB to provide semantic search capabilities over static markdown documentation.

### Technology Stack
- **Backend Framework**: FastAPI (Python 3.11)
- **Database**: PostgreSQL (via SQLAlchemy & Psycopg)
- **Vector Store**: ChromaDB (with Sentence-Transformers for embeddings)
- **LLM**: Ollama (`llama3.1:8b`) / OpenAI-compatible API
- **Tool Protocol**: Model Context Protocol (MCP)

## Phase 1–5 Functionality
- **Phase 1**: Core API setup and PostgreSQL integration.
- **Phase 2**: RAG system implementation with ChromaDB and document ingestion.
- **Phase 3**: MCP integration for standardized database tool calling.
- **Phase 4**: Agent Orchestrator implementation with prompt injection protection.
- **Phase 5**: Full end-to-end live verification and native LLM integration.

## Installation & Setup

### Prerequisites
- Python 3.11+
- PostgreSQL
- Node.js (for MCP server)
- Ollama with `llama3.1:8b` model pulled (`ollama pull llama3.1:8b`)

### 1. Environment Variables
Copy the example environment file:
```bash
cp backend/.env.example backend/.env
```
Update `.env` with your local PostgreSQL credentials and ensure Ollama is targeted:
```env
DATABASE_URL=postgresql+psycopg://postgres:<PASSWORD>@localhost:5433/manufacturing_ai
LLM_API_KEY=ollama
LLM_MODEL=llama3.1:8b
LLM_BASE_URL=http://localhost:11434/v1
```
**Never commit the `.env` file!**

### 2. Database & RAG Ingestion
Initialize the PostgreSQL database:
```bash
python backend/setup_db.py
python backend/seed.py
```
Ingest the manufacturing documents into ChromaDB:
```bash
python backend/ingest.py
```

### 3. Run the Backend
Start the FastAPI server (which automatically spawns the MCP server):
```bash
cd backend
uvicorn app.main:app --reload
```

## How to Run Tests
The project includes a robust 27-test baseline suite that operates fully deterministically by mocking the LLM layer (preserving architecture stability).
```bash
$env:PYTHONPATH="."  # On Windows PowerShell
pytest tests/ -v
```

## Example Agent Queries
Send a POST request to `/api/v1/agent/query`:
```json
{
  "question": "What is the stock status of RM-101?"
}
```

## Project Limitations
- **Multi-tool Workflow Limits**: The `llama3.1:8b` live test successfully calls individual tools (either MCP or RAG) and handles errors gracefully. However, it does not reliably complete a combined multi-tool MCP + RAG workflow sequentially within a single request context without additional guidance or fine-tuning.

## Project Structure
```text
manufacturing-ai-agent/
├── backend/
│   ├── app/
│   │   ├── agent/       # Agent Orchestrator and tool definitions
│   │   ├── api/         # FastAPI routes
│   │   ├── core/        # Configuration and settings
│   │   ├── db/          # PostgreSQL setup and session management
│   │   ├── models/      # SQLAlchemy ORM models
│   │   ├── schemas/     # Pydantic validation schemas
│   │   └── services/    # Business logic (LLM, RAG, Inventory)
│   ├── chroma_data/     # Local Vector DB persistence
│   ├── documents/       # Source manufacturing markdown docs
│   ├── mcp_server/      # Node.js MCP implementation
│   ├── tests/           # Pytest suite
│   ├── ingest.py        # RAG ingestion script
│   ├── requirements.txt # Python dependencies
│   ├── seed.py          # Database seeder
│   └── setup_db.py      # Database initialization
├── phase5_ollama_verification.md
└── README.md
```
