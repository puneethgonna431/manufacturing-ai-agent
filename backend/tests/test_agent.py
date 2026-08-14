import pytest
import json
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.main import app
from app.agent.orchestrator import AgentOrchestrator
from app.agent.tools import AVAILABLE_TOOLS
from app.schemas.agent import AgentQueryRequest

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_agent_query_empty_question(client):
    response = client.post("/api/v1/agent/query", json={"question": ""})
    assert response.status_code == 400

@patch("app.agent.orchestrator.LLMService.generate_response")
def test_agent_inventory_production_workflow(mock_generate, client):
    # Simulate first response: LLM calls inventory tool
    class MockToolCall:
        id = "call_123"
        class function:
            name = "get_inventory_status"
            arguments = '{"product_code": "PCM-500"}'

    class MockResponse1:
        tool_calls = [MockToolCall()]
        content = None

    # Simulate second response: LLM calls production tool
    class MockToolCall2:
        id = "call_456"
        class function:
            name = "get_machine_status"
            arguments = '{"machine_code": "M-101"}'

    class MockResponse2:
        tool_calls = [MockToolCall2()]
        content = None

    class MockResponse3:
        tool_calls = None
        content = "Stock is fine"

    class MockChoice:
        def __init__(self, message):
            self.message = message

    class MockFullResponse:
        def __init__(self, message):
            self.choices = [MockChoice(message)]
            self.usage = None

    mock_generate.side_effect = [
        MockFullResponse(MockResponse1()),
        MockFullResponse(MockResponse2()),
        MockFullResponse(MockResponse3())
    ]

    response = client.post("/api/v1/agent/query", json={"question": "Check PCM-500 stock and M-101 status."})
    assert response.status_code == 200
    data = response.json()
    assert "Stock is fine" in data["answer"]
    assert "get_inventory_status" in data["tools_used"]
    assert "get_machine_status" in data["tools_used"]
    assert data["metadata"]["iterations"] == 3

@patch("app.agent.orchestrator.LLMService.generate_response")
def test_agent_repeated_tool_calls(mock_generate, client):
    # Simulate LLM repeating the exact same tool call infinitely
    class MockToolCall:
        id = "call_123"
        class function:
            name = "get_inventory_status"
            arguments = '{"product_code": "PCM-500"}'

    class MockResponse:
        tool_calls = [MockToolCall()]
        content = None

    class MockResponseEnd:
        tool_calls = None
        content = "Stopped loop"

    class MockChoice:
        def __init__(self, message):
            self.message = message

    class MockFullResponse:
        def __init__(self, message):
            self.choices = [MockChoice(message)]
            self.usage = None

    mock_generate.side_effect = [
        MockFullResponse(MockResponse()),
        MockFullResponse(MockResponse()),
        MockFullResponse(MockResponseEnd())
    ]

    response = client.post("/api/v1/agent/query", json={"question": "Loop test"})
    assert response.status_code == 200
    data = response.json()
    assert data["metadata"]["iterations"] == 3

@patch("app.agent.orchestrator.LLMService.generate_response")
def test_agent_max_iterations(mock_generate, client):
    # Simulate LLM always returning unique tool calls to hit MAX_AGENT_ITERATIONS (5)
    def side_effect(*args, **kwargs):
        class MockToolCall:
            id = f"call_{len(kwargs.get('messages', []))}"
            class function:
                name = "get_inventory_status"
                arguments = f'{{"product_code": "PCM-{len(kwargs.get("messages", []))}"}}'
        class MockResponse:
            tool_calls = [MockToolCall()]
            content = None
        class MockChoice:
            def __init__(self, message):
                self.message = message
        class MockFullResponse:
            def __init__(self, message):
                self.choices = [MockChoice(message)]
                self.usage = None
        return MockFullResponse(MockResponse())

    mock_generate.side_effect = side_effect

    response = client.post("/api/v1/agent/query", json={"question": "Spam tools"})
    assert response.status_code == 200
    data = response.json()
    assert data["metadata"]["status"] == "max_iterations_reached"
    assert data["metadata"]["iterations"] == 5

@patch("app.agent.orchestrator.LLMService.generate_response")
def test_agent_invalid_tool_name(mock_generate, client):
    class MockToolCall:
        id = "call_123"
        class function:
            name = "does_not_exist"
            arguments = '{}'

    class MockResponse1:
        tool_calls = [MockToolCall()]
        content = None

    class MockResponse2:
        tool_calls = None
        content = "Failed"

    class MockChoice:
        def __init__(self, message):
            self.message = message

    class MockFullResponse:
        def __init__(self, message):
            self.choices = [MockChoice(message)]
            self.usage = None

    mock_generate.side_effect = [
        MockFullResponse(MockResponse1()),
        MockFullResponse(MockResponse2())
    ]

    response = client.post("/api/v1/agent/query", json={"question": "Invalid tool test"})
    assert response.status_code == 200
    data = response.json()
    assert "Failed" in data["answer"]
    assert data["metadata"]["iterations"] == 2

@patch("app.agent.orchestrator.LLMService.generate_response")
def test_agent_rag_and_production_workflow(mock_generate, client):
    # Simulate RAG call
    class MockToolCallRAG:
        id = "call_rag"
        class function:
            name = "query_rag"
            arguments = '{"question": "What is the safety procedure?"}'

    class MockResponse1:
        tool_calls = [MockToolCallRAG()]
        content = None

    class MockResponse2:
        tool_calls = None
        content = "Safety procedure info..."

    class MockChoice:
        def __init__(self, message):
            self.message = message

    class MockFullResponse:
        def __init__(self, message):
            self.choices = [MockChoice(message)]
            self.usage = None

    mock_generate.side_effect = [
        MockFullResponse(MockResponse1()),
        MockFullResponse(MockResponse2())
    ]

    # We must patch RAG tool or rely on it returning empty because Chroma is empty in this test session
    response = client.post("/api/v1/agent/query", json={"question": "Tell me safety procedure for M-101."})

    assert response.status_code == 200
    data = response.json()
    assert "query_rag" in data["tools_used"]
    # Sources list might be empty if RAG had no docs, but it shouldn't crash.
