import os
import chromadb
from chromadb.config import Settings as ChromaSettings
from chromadb.utils import embedding_functions
from app.core.config import settings

# ChromaDB persists data to a local directory within the backend folder
CHROMA_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "chroma_data")

class ChromaService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ChromaService, cls).__new__(cls)
            cls._instance.initialize()
        return cls._instance

    def initialize(self):
        # Create persistent Chroma client
        self.client = chromadb.PersistentClient(path=CHROMA_DATA_DIR)

        # Use sentence-transformers embedding function
        self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=settings.EMBEDDING_MODEL
        )

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="manufacturing_docs",
            embedding_function=self.embedding_function
        )

    def add_documents(self, ids, documents, metadatas):
        """Add documents to Chroma. Since we generate deterministic IDs based on source_path and chunk_index,
        this will automatically update/overwrite if they already exist."""
        self.collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )

    def query(self, query_text: str, n_results: int = 3):
        return self.collection.query(
            query_texts=[query_text],
            n_results=n_results
        )

    def get_collection_count(self) -> int:
        return self.collection.count()

    def get_unique_document_count(self) -> int:
        result = self.collection.get(include=["metadatas"])
        metadatas = result.get("metadatas", [])
        if not metadatas:
            return 0

        unique_docs = set()
        for meta in metadatas:
            if meta and "document_name" in meta:
                unique_docs.add(meta["document_name"])

        return len(unique_docs)
