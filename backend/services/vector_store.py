
from pathlib import Path

import chromadb

from backend.core.config import settings


class VectorStore:
    def __init__(self):
        persist_directory = Path(settings.CHROMA_PERSIST_DIRECTORY)
        persist_directory.mkdir(parents=True, exist_ok=True)

        self.client = chromadb.PersistentClient(
            path=str(persist_directory)
        )

        self.collection = self.client.get_or_create_collection(
            name=settings.COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    def add_documents(
        self,
        ids: list[str],
        documents: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict],
    ):
        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def search(
        self,
        query_embedding: list[float],
        n_results: int = 5,
    ):
        if self.collection.count() == 0:
            return []

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, self.collection.count()),
            include=["documents", "metadatas", "distances"],
        )

        matches = []

        for index, document in enumerate(results["documents"][0]):
            matches.append({
                "document": document,
                "metadata": results["metadatas"][0][index],
                "distance": results["distances"][0][index],
            })

        return matches

    def delete_by_source(self, filename: str):
        results = self.collection.get(
            where={"source": filename},
            include=["metadatas"],
        )

        ids = results["ids"]

        if ids:
            self.collection.delete(ids=ids)

        return len(ids)

    def get_stats(self):
        return {
            "collection_name": self.collection.name,
            "total_chunks": self.collection.count(),
            "database": "ChromaDB",
            "status": "Connected",
        }


vector_store = VectorStore()
