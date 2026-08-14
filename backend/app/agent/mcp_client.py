import sys
import os
import json
import logging
import asyncio
from contextlib import AsyncExitStack
from typing import Dict, Any, List
from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters
from app.agent.tools import AgentTool
from app.schemas.agent import ToolResult

logger = logging.getLogger(__name__)

class MCPClientManager:
    _instance = None

    def __init__(self):
        self.client: ClientSession = None
        self.mcp_tools: Dict[str, AgentTool] = {}
        self._exit_stack = AsyncExitStack()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    async def startup(self):
        server_parameters = StdioServerParameters(
            command=sys.executable,
            args=["-m", "mcp_server.server"],
            env=os.environ.copy()
        )

        logger.info("Connecting to MCP server...")
        try:
            read, write = await self._exit_stack.enter_async_context(stdio_client(server_parameters))
            self.client = await self._exit_stack.enter_async_context(ClientSession(read, write))
            await self.client.initialize()

            logger.info("MCP server connected successfully.")
            await self.discover_tools()
        except Exception as e:
            logger.error(f"Failed to connect to MCP server: {e}")
            self.client = None
            await self._exit_stack.aclose()

    async def shutdown(self):
        logger.info("Closing MCP server connection...")
        try:
            await self._exit_stack.aclose()
        except Exception as e:
            logger.error(f"Error closing MCP client: {e}")
        finally:
            self.client = None

    async def discover_tools(self):
        if not self.client:
            return

        logger.info("Discovering tools from MCP server...")
        try:
            tools_response = await self.client.list_tools()
            for mcp_tool in tools_response.tools:
                logger.info(f"Discovered MCP tool: {mcp_tool.name}")
                self.mcp_tools[mcp_tool.name] = self._adapt_mcp_tool(mcp_tool)
        except Exception as e:
            logger.error(f"Error discovering MCP tools: {e}")

    def _adapt_mcp_tool(self, mcp_tool) -> AgentTool:
        """Adapts an MCP tool to the AgentTool interface."""

        async def adapted_callable(**kwargs) -> ToolResult:
            if not self.client:
                return ToolResult(
                    success=False,
                    tool_name=mcp_tool.name,
                    error="MCP client is not connected."
                )

            try:
                # Call tool returns a CallToolResult
                result = await asyncio.wait_for(
                    self.client.call_tool(mcp_tool.name, kwargs),
                    timeout=10.0
                )

                # Assuming the MCP tool returns JSON string in content
                text_content = result.content[0].text if result.content else "{}"
                try:
                    data = json.loads(text_content)
                    if "error" in data:
                        return ToolResult(
                            success=False,
                            tool_name=mcp_tool.name,
                            error=data["error"],
                            metadata={"source": "mcp"}
                        )
                    return ToolResult(
                        success=True,
                        tool_name=mcp_tool.name,
                        data=data,
                        metadata={"source": "mcp"}
                    )
                except json.JSONDecodeError:
                    return ToolResult(
                        success=True,
                        tool_name=mcp_tool.name,
                        data={"response": text_content},
                        metadata={"source": "mcp"}
                    )
            except Exception as e:
                return ToolResult(
                    success=False,
                    tool_name=mcp_tool.name,
                    error=f"MCP Error: {str(e)}"
                )

        # Build schema compliant with OpenAI tool calling
        schema = {
            "type": "function",
            "function": {
                "name": mcp_tool.name,
                "description": mcp_tool.description,
                "parameters": mcp_tool.input_schema
            }
        }

        return AgentTool(
            name=mcp_tool.name,
            description=mcp_tool.description,
            schema=schema,
            callable=adapted_callable
        )
