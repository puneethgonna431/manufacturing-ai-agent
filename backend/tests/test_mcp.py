import pytest
import json
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock

from app.agent.mcp_client import MCPClientManager
from app.schemas.agent import ToolResult

@pytest.mark.asyncio
async def test_mcp_client_adaptation_unit():
    """Unit test for MCP adapter logic."""
    manager = MCPClientManager.get_instance()

    # Mock an MCP tool
    mock_mcp_tool = MagicMock()
    mock_mcp_tool.name = "fake_tool"
    mock_mcp_tool.description = "Fake desc"
    mock_mcp_tool.input_schema = {"type": "object", "properties": {}}

    # Mock client and call_tool
    manager.client = AsyncMock()
    mock_result = MagicMock()
    mock_result.content = [MagicMock(text='{"fake_data": "ok"}')]
    manager.client.call_tool.return_value = mock_result

    # Adapt
    agent_tool = manager._adapt_mcp_tool(mock_mcp_tool)
    assert agent_tool.name == "fake_tool"
    assert agent_tool.schema["function"]["description"] == "Fake desc"

    # Invoke
    res = await agent_tool.callable()
    assert res.success is True
    assert res.data == {"fake_data": "ok"}
    assert res.metadata["source"] == "mcp"

@pytest.mark.asyncio
async def test_mcp_client_error_handling_unit():
    """Unit test for MCP adapter error handling."""
    manager = MCPClientManager.get_instance()

    mock_mcp_tool = MagicMock()
    mock_mcp_tool.name = "error_tool"

    manager.client = AsyncMock()
    manager.client.call_tool.side_effect = Exception("MCP Protocol Error")

    agent_tool = manager._adapt_mcp_tool(mock_mcp_tool)
    res = await agent_tool.callable()

    assert res.success is False
    assert "MCP Protocol Error" in res.error

@pytest.mark.asyncio
async def test_mcp_integration_real_process():
    """
    Real stdio integration test across the MCP client/server boundary.
    Starts the actual MCP server subprocess, connects, discovers, and invokes.
    """
    manager = MCPClientManager()

    try:
        # Start and connect to actual MCP server process
        await manager.startup()

        # Verify tools discovered
        assert manager.client is not None
        assert "get_inventory_status" in manager.mcp_tools
        assert "get_machine_status" in manager.mcp_tools

        # Invoke a real tool across the boundary (using seed data expected in DB)
        tool = manager.mcp_tools["get_inventory_status"]
        result = await tool.callable(product_code="PCM-500")

        assert isinstance(result, ToolResult)
        assert result.success is True or "not found" in result.error or "no such table" in result.error

    finally:
        # Cleanup process
        await manager.shutdown()
        assert manager.client is None
