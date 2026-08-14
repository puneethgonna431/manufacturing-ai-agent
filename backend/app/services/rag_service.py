from typing import List, Dict, Any, Tuple
from app.services.chroma_service import ChromaService
from app.services.llm_service import LLMService
from app.core.config import settings

class RAGService:
    def __init__(self, mock_llm: bool = False):
        self.chroma = ChromaService()
        self.llm = LLMService(mock=mock_llm)

    def build_context(self, documents: List[str], metadatas: List[Dict[str, Any]]) -> str:
        """Constructs the context block from retrieved chunks."""
        context_parts = []
        for i, (doc, meta) in enumerate(zip(documents, metadatas)):
            source = meta.get("document_name", "Unknown Source")
            chunk_idx = meta.get("chunk_index", "N/A")
            context_parts.append(f"SOURCE: {source}\nCHUNK: {chunk_idx}\n{doc}\n")

        return "\n".join(context_parts)

    def query(self, question: str, top_k: int = None) -> Tuple[str, List[Dict]]:
        if top_k is None:
            top_k = settings.RAG_TOP_K

        # 1. Retrieve relevant chunks
        results = self.chroma.query(query_text=question, n_results=top_k)

        # Extract documents and metadata from results
        documents = results["documents"][0] if results["documents"] else []
        metadatas = results["metadatas"][0] if results["metadatas"] else []
        distances = results["distances"][0] if results.get("distances") else []

        # If no documents retrieved
        if not documents:
            return "The available documents do not contain enough information to answer this question.", []

        # 2. Build context
        context_text = self.build_context(documents, metadatas)

        # 3. Grounded Prompt
        system_prompt = (
            "You are a knowledgeable AI assistant for a manufacturing enterprise.\n"
            "Your task is to answer the user's question based strictly on the provided context.\n"
            "Follow these rules explicitly:\n"
            "1. Answer ONLY using the supplied context.\n"
            "2. Do not invent facts that are not supported by the context.\n"
            "3. If the answer is not present in the retrieved context, clearly say that the available documents do not contain enough information.\n"
            "4. Distinguish uncertainty from factual information.\n"
            "5. Provide source references (e.g., [document_name.md]) for the retrieved information in your answer.\n"
        )

        user_prompt = f"Context Information:\n{context_text}\n\nUser Question:\n{question}"

        # 4. Generate answer
        answer = self.llm.generate_response(system_prompt, user_prompt)

        # 5. Format sources
        sources = []
        for i, meta in enumerate(metadatas):
            similarity_score = 1.0 - distances[i] if distances else 0.0 # simple conversion if cosine distance
            sources.append({
                "document": meta.get("document_name"),
                "chunk_index": meta.get("chunk_index"),
                "similarity_score": round(similarity_score, 4)
            })

        return answer, sources

    def get_status(self) -> Dict[str, Any]:
        count = self.chroma.get_collection_count()
        unique_docs_count = self.chroma.get_unique_document_count()

        return {
            "documents": unique_docs_count,
            "chunks": count,
            "embedding_model": settings.EMBEDDING_MODEL,
            "status": "ready" if count > 0 else "empty"
        }
