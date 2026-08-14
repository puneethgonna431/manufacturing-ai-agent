import pytest
import os
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from app.main import app
from app.services.rag_service import RAGService
from app.services.chroma_service import ChromaService
from app.services.llm_service import LLMService

# Mock ChromaDB persistent client to use EphemeralClient for tests
@pytest.fixture(scope="module", autouse=True)
def mock_chroma_client():
    import chromadb
    with patch("chromadb.PersistentClient", side_effect=lambda path: chromadb.EphemeralClient()):
        # Reset the singleton for tests
        ChromaService._instance = None
        yield
        ChromaService._instance = None

@pytest.fixture(scope="module")
def rag_service():
    return RAGService(mock_llm=True)

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client

def test_chunk_text():
    from ingest import chunk_text
    text = "A" * 1000
    chunks = chunk_text(text, chunk_size=500, chunk_overlap=50)
    assert len(chunks) == 3
    assert len(chunks[0]) == 500
    assert len(chunks[1]) == 500
    assert len(chunks[2]) == 100 # (1000 - 500 - 400) = 100

def test_chroma_insertion_and_retrieval(rag_service):
    chroma = rag_service.chroma
    chroma.add_documents(
        ids=["test_1", "test_2"],
        documents=["Machine temperature exceeds 80C.", "Inventory stock is low."],
        metadatas=[
            {"document_name": "doc1.md", "chunk_index": 0},
            {"document_name": "doc2.md", "chunk_index": 0}
        ]
    )

    assert chroma.get_collection_count() >= 2

    results = chroma.query("What happens when temperature is high?", n_results=1)
    assert len(results["documents"][0]) == 1
    assert "temperature" in results["documents"][0][0].lower()

def test_rag_status_api(client):
    response = client.get("/api/v1/rag/status")
    assert response.status_code == 200
    data = response.json()
    assert "chunks" in data
    assert "documents" in data
    assert data["documents"] == 2  # from test_chroma_insertion_and_retrieval
    assert data["chunks"] >= 2
    assert data["status"] in ["ready", "empty"]

def test_rag_query_empty_question(client):
    response = client.post("/api/v1/rag/query", json={"question": ""})
    assert response.status_code == 400

@patch("app.services.rag_service.LLMService.generate_response")
def test_rag_query_grounded_answer(mock_generate, client, rag_service):
    # Ensure some data exists
    rag_service.chroma.client.delete_collection("manufacturing_docs")
    rag_service.chroma.collection = rag_service.chroma.client.create_collection("manufacturing_docs", embedding_function=rag_service.chroma.embedding_function)

    rag_service.chroma.add_documents(
        ids=["safety_1"],
        documents=["If a machine temperature exceeds 80°C, the operator must immediately halt production."],
        metadatas=[{"document_name": "machine_safety.md", "chunk_index": 0}]
    )

    # Mock LLM response to simulate grounded answer
    mock_generate.return_value = "The operator must halt production [machine_safety.md]."

    response = client.post("/api/v1/rag/query", json={
        "question": "What if temperature is above 80C?",
        "top_k": 1
    })

    assert response.status_code == 200
    data = response.json()
    assert "halt production" in data["answer"]
    assert len(data["sources"]) > 0
    assert data["sources"][0]["document"] == "machine_safety.md"

@patch("app.services.rag_service.LLMService.generate_response")
def test_rag_query_out_of_scope(mock_generate, client, rag_service):
    # Mock LLM to simulate out of scope answer
    mock_generate.return_value = "The available documents do not contain enough information."

    response = client.post("/api/v1/rag/query", json={
        "question": "What is the capital of France?",
        "top_k": 2
    })

    assert response.status_code == 200
    assert "not contain enough information" in response.json()["answer"]
