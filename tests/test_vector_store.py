
from backend.services.vector_store import VectorStore


def create_test_store(tmp_path):
    return VectorStore.__new__(VectorStore), tmp_path


def test_add_documents(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "backend.services.vector_store.settings.CHROMA_PERSIST_DIRECTORY",
        str(tmp_path / "chroma_test"),
    )

    store = VectorStore()

    store.add_documents(
        ids=["doc_1"],
        documents=["Employee leave policy"],
        embeddings=[[0.1, 0.2, 0.3]],
        metadatas=[
            {
                "source": "employee_handbook.txt",
                "chunk_index": 0,
            }
        ],
    )

    assert store.collection.count() == 1


def test_search_documents(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "backend.services.vector_store.settings.CHROMA_PERSIST_DIRECTORY",
        str(tmp_path / "chroma_test"),
    )

    store = VectorStore()

    store.add_documents(
        ids=["doc_1"],
        documents=["Employee leave policy"],
        embeddings=[[0.1, 0.2, 0.3]],
        metadatas=[
            {
                "source": "employee_handbook.txt",
                "chunk_index": 0,
            }
        ],
    )

    results = store.search(
        query_embedding=[0.1, 0.2, 0.3],
        n_results=5,
    )

    assert len(results) == 1
    assert results[0]["document"] == "Employee leave policy"
    assert results[0]["metadata"]["source"] == "employee_handbook.txt"
    assert "distance" in results[0]


def test_search_empty_collection(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "backend.services.vector_store.settings.CHROMA_PERSIST_DIRECTORY",
        str(tmp_path / "chroma_test"),
    )

    store = VectorStore()

    results = store.search(
        query_embedding=[0.1, 0.2, 0.3],
    )

    assert results == []


def test_search_limits_results(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "backend.services.vector_store.settings.CHROMA_PERSIST_DIRECTORY",
        str(tmp_path / "chroma_test"),
    )

    store = VectorStore()

    store.add_documents(
        ids=["doc_1", "doc_2", "doc_3"],
        documents=[
            "Employee handbook",
            "IT security policy",
            "Remote work policy",
        ],
        embeddings=[
            [0.1, 0.2, 0.3],
            [0.2, 0.3, 0.4],
            [0.3, 0.4, 0.5],
        ],
        metadatas=[
            {"source": "employee.txt", "chunk_index": 0},
            {"source": "security.txt", "chunk_index": 0},
            {"source": "remote.txt", "chunk_index": 0},
        ],
    )

    results = store.search(
        query_embedding=[0.1, 0.2, 0.3],
        n_results=2,
    )

    assert len(results) == 2


def test_delete_by_source(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "backend.services.vector_store.settings.CHROMA_PERSIST_DIRECTORY",
        str(tmp_path / "chroma_test"),
    )

    store = VectorStore()

    store.add_documents(
        ids=["doc_1", "doc_2", "doc_3"],
        documents=[
            "Employee handbook",
            "Employee leave policy",
            "IT security policy",
        ],
        embeddings=[
            [0.1, 0.2, 0.3],
            [0.2, 0.3, 0.4],
            [0.3, 0.4, 0.5],
        ],
        metadatas=[
            {"source": "employee.txt", "chunk_index": 0},
            {"source": "employee.txt", "chunk_index": 1},
            {"source": "security.txt", "chunk_index": 0},
        ],
    )

    deleted_count = store.delete_by_source("employee.txt")

    assert deleted_count == 2
    assert store.collection.count() == 1


def test_delete_nonexistent_source(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "backend.services.vector_store.settings.CHROMA_PERSIST_DIRECTORY",
        str(tmp_path / "chroma_test"),
    )

    store = VectorStore()

    deleted_count = store.delete_by_source("missing.txt")

    assert deleted_count == 0
    assert store.collection.count() == 0
