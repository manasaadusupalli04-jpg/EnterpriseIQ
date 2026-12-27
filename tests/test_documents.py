
import pytest

from fastapi.testclient import TestClient

from backend.main import app
from backend.api import documents as documents_module


client = TestClient(app)


def test_list_documents(monkeypatch, tmp_path):
    monkeypatch.setattr(
        documents_module.settings,
        "DOCUMENTS_DIRECTORY",
        str(tmp_path),
    )

    (tmp_path / "employee_handbook.txt").write_text(
        "Employee handbook",
        encoding="utf-8",
    )

    (tmp_path / "notes.pdf").write_text(
        "PDF placeholder",
        encoding="utf-8",
    )

    (tmp_path / "image.png").write_text(
        "Not supported",
        encoding="utf-8",
    )

    response = client.get("/api/documents/list")

    assert response.status_code == 200
    assert response.json()["total_documents"] == 2


def test_list_documents_creates_directory(monkeypatch, tmp_path):
    new_directory = tmp_path / "new_documents"

    monkeypatch.setattr(
        documents_module.settings,
        "DOCUMENTS_DIRECTORY",
        str(new_directory),
    )

    response = client.get("/api/documents/list")

    assert response.status_code == 200
    assert response.json()["total_documents"] == 0
    assert new_directory.exists()


def test_list_documents_ignores_directories(monkeypatch, tmp_path):
    monkeypatch.setattr(
        documents_module.settings,
        "DOCUMENTS_DIRECTORY",
        str(tmp_path),
    )

    folder = tmp_path / "folder.txt"
    folder.mkdir()

    response = client.get("/api/documents/list")

    assert response.status_code == 200
    assert response.json()["total_documents"] == 0


def test_upload_document_success(monkeypatch, tmp_path):
    monkeypatch.setattr(
        documents_module.settings,
        "DOCUMENTS_DIRECTORY",
        str(tmp_path),
    )

    async def fake_process_document(file_path):
        return {
            "filename": file_path.name,
            "chunks_created": 1,
            "characters_extracted": 20,
            "status": "processed",
        }

    monkeypatch.setattr(
        documents_module.document_service,
        "process_document",
        fake_process_document,
    )

    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "sample.txt",
                b"Sample enterprise document",
                "text/plain",
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "processed"
    assert (tmp_path / "sample.txt").exists()


def test_upload_rejects_unsupported_file(monkeypatch, tmp_path):
    monkeypatch.setattr(
        documents_module.settings,
        "DOCUMENTS_DIRECTORY",
        str(tmp_path),
    )

    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "image.png",
                b"fake image content",
                "image/png",
            )
        },
    )

    assert response.status_code == 400
    assert "Only PDF, DOCX and TXT" in response.json()["detail"]


def test_upload_rejects_duplicate_filename(monkeypatch, tmp_path):
    monkeypatch.setattr(
        documents_module.settings,
        "DOCUMENTS_DIRECTORY",
        str(tmp_path),
    )

    existing_file = tmp_path / "employee_handbook.txt"
    existing_file.write_text(
        "Existing document",
        encoding="utf-8",
    )

    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "employee_handbook.txt",
                b"New document content",
                "text/plain",
            )
        },
    )

    assert response.status_code == 409
    assert existing_file.read_text(encoding="utf-8") == "Existing document"


def test_upload_rejects_empty_file(monkeypatch, tmp_path):
    monkeypatch.setattr(
        documents_module.settings,
        "DOCUMENTS_DIRECTORY",
        str(tmp_path),
    )

    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Uploaded file is empty."


def test_upload_rejects_oversized_file(monkeypatch, tmp_path):
    monkeypatch.setattr(
        documents_module.settings,
        "DOCUMENTS_DIRECTORY",
        str(tmp_path),
    )

    large_content = b"x" * (documents_module.MAX_FILE_SIZE + 1)

    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "large.txt",
                large_content,
                "text/plain",
            )
        },
    )

    assert response.status_code == 413
    assert "20 MB limit" in response.json()["detail"]


@pytest.mark.parametrize(
    "error",
    [
        ValueError("Invalid document content."),
        RuntimeError("Document processing failed."),
    ],
)
def test_upload_processing_error_cleanup(
    monkeypatch,
    tmp_path,
    error,
):
    monkeypatch.setattr(
        documents_module.settings,
        "DOCUMENTS_DIRECTORY",
        str(tmp_path),
    )

    async def fake_process_document(file_path):
        raise error

    monkeypatch.setattr(
        documents_module.document_service,
        "process_document",
        fake_process_document,
    )

    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "failed.txt",
                b"Valid file content",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400
    assert not (tmp_path / "failed.txt").exists()


def test_upload_unexpected_error_cleanup(monkeypatch, tmp_path):
    monkeypatch.setattr(
        documents_module.settings,
        "DOCUMENTS_DIRECTORY",
        str(tmp_path),
    )

    async def fake_process_document(file_path):
        raise Exception("Unexpected processing error.")

    monkeypatch.setattr(
        documents_module.document_service,
        "process_document",
        fake_process_document,
    )

    test_client = TestClient(
        app,
        raise_server_exceptions=False,
    )

    response = test_client.post(
        "/api/documents/upload",
        files={
            "file": (
                "unexpected.txt",
                b"Valid file content",
                "text/plain",
            )
        },
    )

    assert response.status_code == 500
    assert not (tmp_path / "unexpected.txt").exists()


def test_delete_document_success(monkeypatch, tmp_path):
    monkeypatch.setattr(
        documents_module.settings,
        "DOCUMENTS_DIRECTORY",
        str(tmp_path),
    )

    document = tmp_path / "sample.txt"
    document.write_text("Sample document", encoding="utf-8")

    monkeypatch.setattr(
        documents_module.vector_store,
        "delete_by_source",
        lambda filename: 1,
    )

    response = client.delete("/api/documents/sample.txt")

    assert response.status_code == 200
    assert response.json()["deleted_chunks"] == 1
    assert not document.exists()


def test_delete_missing_document(monkeypatch, tmp_path):
    monkeypatch.setattr(
        documents_module.settings,
        "DOCUMENTS_DIRECTORY",
        str(tmp_path),
    )

    response = client.delete("/api/documents/missing.txt")

    assert response.status_code == 404


def test_delete_invalid_filename(monkeypatch, tmp_path):
    monkeypatch.setattr(
        documents_module.settings,
        "DOCUMENTS_DIRECTORY",
        str(tmp_path),
    )

    response = client.delete("/api/documents/sample.exe")

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid document filename."


def test_delete_vector_store_error(monkeypatch, tmp_path):
    monkeypatch.setattr(
        documents_module.settings,
        "DOCUMENTS_DIRECTORY",
        str(tmp_path),
    )

    document = tmp_path / "sample.txt"
    document.write_text("Sample document", encoding="utf-8")

    def fake_delete(filename):
        raise RuntimeError("Vector database unavailable.")

    monkeypatch.setattr(
        documents_module.vector_store,
        "delete_by_source",
        fake_delete,
    )

    response = client.delete("/api/documents/sample.txt")

    assert response.status_code == 500
    assert "Vector database unavailable." in response.json()["detail"]
    assert document.exists()
