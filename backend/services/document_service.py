from pathlib import Path
import hashlib

import pymupdf
from docx import Document

from backend.core.config import settings
from backend.services.embedding_service import embedding_service
from backend.services.vector_store import vector_store


class DocumentService:

    def extract_text(self, file_path: Path) -> str:
        extension = file_path.suffix.lower()

        if extension == ".pdf":
           with pymupdf.open(file_path) as pdf:
                return "\n".join(
                    page.get_text() for page in pdf
                )

        if extension == ".docx":
            document = Document(file_path)
            return "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
            )

        if extension == ".txt":
            return file_path.read_text(encoding="utf-8")

        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    def split_text(
        self,
        text: str,
        chunk_size: int = 1000,
        overlap: int = 200,
    ) -> list[str]:

        words = text.split()

        if not words:
            return []

        chunks = []
        start = 0

        while start < len(words):
            end = min(start + chunk_size, len(words))

            chunks.append(" ".join(words[start:end]))

            if end == len(words):
                break

            start = end - overlap

        return chunks

    async def process_document(self, file_path: Path):

        text = self.extract_text(file_path)

        if not text.strip():
            raise ValueError("The document contains no readable text.")

        chunks = self.split_text(text)

        document_hash = hashlib.sha256(
            text.encode("utf-8")
        ).hexdigest()

        embeddings = []

        for chunk in chunks:
            embedding = await embedding_service.generate_embedding(
                chunk
            )
            embeddings.append(embedding)

        ids = [
            f"{document_hash}_{index}"
            for index in range(len(chunks))
        ]

        metadatas = [
            {
                "source": file_path.name,
                "chunk_index": index,
                "document_hash": document_hash,
            }
            for index in range(len(chunks))
        ]

        vector_store.add_documents(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas,
        )

        return {
            "filename": file_path.name,
            "chunks_created": len(chunks),
            "characters_extracted": len(text),
            "status": "processed",
        }


document_service = DocumentService()