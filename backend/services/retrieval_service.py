
import math

from backend.services.embedding_service import embedding_service
from backend.services.vector_store import vector_store


class RetrievalService:

    async def retrieve(
        self,
        query: str,
        top_k: int = 5,
        max_per_source: int = 3,
    ) -> list[dict]:

        query = query.strip()

        if not query or top_k <= 0:
            return []

        query_embedding = await embedding_service.generate_embedding(
            query
        )

        # Retrieve extra candidates so we can remove duplicates
        # and still return enough useful results.
        candidate_count = max(top_k * 3, top_k)

        results = vector_store.search(
            query_embedding=query_embedding,
            n_results=candidate_count,
        )

        candidates = []
        seen_chunks = set()

        for item in results:
            document = (item.get("document") or "").strip()
            metadata = item.get("metadata") or {}
            source = metadata.get("source")

            if not document or not source:
                continue

            # Remove duplicate copies of the same chunk.
            normalized_document = " ".join(document.lower().split())
            chunk_key = (source, normalized_document)

            if chunk_key in seen_chunks:
                continue

            seen_chunks.add(chunk_key)

            try:
                distance = float(item.get("distance", 2.0))
            except (TypeError, ValueError):
                distance = 2.0

            if not math.isfinite(distance):
                distance = 2.0

            candidates.append({
                **item,
                "document": document,
                "metadata": metadata,
                "distance": distance,
            })

        # ChromaDB cosine distance: lower values are better matches.
        candidates.sort(key=lambda item: item["distance"])

        selected = []
        source_counts = {}

        for item in candidates:
            source = item["metadata"]["source"]

            if source_counts.get(source, 0) >= max_per_source:
                continue

            selected.append(item)
            source_counts[source] = source_counts.get(source, 0) + 1

            if len(selected) >= top_k:
                break

        return selected


retrieval_service = RetrievalService()
