from typing import Callable, Dict, Any
from app.services.rag_service import RAGService
from app.schemas.agent import ToolResult

class AgentTool:
    def __init__(self, name: str, description: str, schema: Dict[str, Any], callable: Callable):
        self.name = name
        self.description = description
        self.schema = schema
        self.callable = callable

def _query_rag(question: str) -> ToolResult:
    try:
        rag = RAGService(mock_llm=True)
        results = rag.chroma.query(query_text=question, n_results=3)
        documents = results["documents"][0] if results.get("documents") else []
        metadatas = results["metadatas"][0] if results.get("metadatas") else []

        if not documents:
            return ToolResult(success=True, tool_name="query_rag", data={"context": "No relevant documents found."})

        context = rag.build_context(documents, metadatas)
        return ToolResult(
            success=True,
            tool_name="query_rag",
            data={"context": context},
            metadata={"sources": metadatas}
        )
    except Exception as e:
        return ToolResult(success=False, tool_name="query_rag", error=str(e))

rag_tool = AgentTool(
    name="query_rag",
    description="Search the manufacturing knowledge base (SOPs, guidelines, manuals) for unstructured information. Use this when asking about procedures, policies, or general knowledge.",
    schema={
        "type": "function",
        "function": {
            "name": "query_rag",
            "description": "Search the manufacturing knowledge base for unstructured information.",
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {"type": "string", "description": "The specific question to search in the knowledge base."}
                },
                "required": ["question"]
            }
        }
    },
    callable=_query_rag
)

AVAILABLE_TOOLS = {
    "query_rag": rag_tool
}
