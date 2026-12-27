
import asyncio

import pymupdf
import pytest
from docx import Document

import backend.services.document_service as document_module
from backend.services.document_service import DocumentService


def test_extract_txt(tmp_path):
    service = DocumentService()
    file_path = tmp_path / "sample.txt"
    file_path.write_text("EnterpriseIQ text extraction works.", encoding="utf-8")

    result = service.extract_text(file_path)

    assert result == "EnterpriseIQ text extraction works."


def test_extract_docx(tmp_path):
    service = DocumentService()
    file_path = tmp_path / "sample.docx"

    document = Document()
    document.add_paragraph("Employee handbook")
    document.add_paragraph("Company policies")
    document.save(file_path)

    result = service.extract_text(file_path)

    assert "Employee handbook" in result
    assert "Company policies" in result


def test_extract_pdf(tmp_path):
    service = DocumentService()
    file_path = tmp_path / "sample.pdf"

    with pymupdf.open() as pdf:
        page = pdf.new_page()
        page.insert_text((72, 72), "PDF extraction works.")
        pdf.save(file_path)

    result = service.extract_text(file_path)

    assert "PDF extraction works." in result


def test_unsupported_file_format(tmp_path):
    service = DocumentService()
    file_path = tmp_path / "sample.csv"
    file_path.write_text("name,value", encoding="utf-8")

    with pytest.raises(ValueError, match="Unsupported file format"):
        service.extract_text(file_path)


def test_split_text_with_overlap():
    service = DocumentService()

    text = "one two three four five six seven eight nine ten"

    chunks = service.split_text(
        text,
        chunk_size=4,
        overlap=1,
    )

    assert chunks == [
        "one two three four",
        "four five six seven",
        "seven eight nine ten",
    ]


def test_split_empty_text():
    service = DocumentService()

    assert service.split_text("   ") == []


def test_process_empty_document(tmp_path, monkeypatch):
    service = DocumentService()
    file_path = tmp_path / "empty.txt"
    file_path.write_text("   ", encoding="utf-8")

    monkeypatch.setattr(
        service,
        "extract_text",
        lambda path: "   ",
    )

    with pytest.raises(ValueError, match="no readable text"):
        asyncio.run(service.process_document(file_path))


def test_process_document_success(tmp_path, monkeypatch):
    service = DocumentService()
    file_path = tmp_path / "sample.txt"

    text = "This is a sample enterprise document."
    file_path.write_text(text, encoding="utf-8")

    async def fake_generate_embedding(chunk):
        return [0.1, 0.2, 0.3]

    captured = {}

    def fake_add_documents(**kwargs):
        captured.update(kwargs)

    monkeypatch.setattr(
        document_module.embedding_service,
        "generate_embedding",
        fake_generate_embedding,
    )

    monkeypatch.setattr(
        document_module.vector_store,
        "add_documents",
        fake_add_documents,
    )

    result = asyncio.run(
        service.process_document(file_path)
    )

    assert result["filename"] == "sample.txt"
    assert result["chunks_created"] == 1
    assert result["characters_extracted"] == len(text)
    assert result["status"] == "processed"

    assert len(captured["ids"]) == 1
    assert captured["documents"] == [text]
    assert captured["embeddings"] == [[0.1, 0.2, 0.3]]
    assert captured["metadatas"][0]["source"] == "sample.txt"
    assert captured["metadatas"][0]["chunk_index"] == 0
