
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.core.config import settings
from backend.services.document_service import document_service
from backend.services.vector_store import vector_store


router = APIRouter(prefix="/api/documents", tags=["Documents"])

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE = 20 * 1024 * 1024


# List all uploaded documents
@router.get("/list")
async def list_documents():

    documents_directory = Path(settings.DOCUMENTS_DIRECTORY)
    documents_directory.mkdir(parents=True, exist_ok=True)

    files = []

    for file_path in documents_directory.iterdir():
        if (
            file_path.is_file()
            and file_path.suffix.lower() in ALLOWED_EXTENSIONS
        ):
            files.append({
                "filename": file_path.name,
                "file_type": file_path.suffix.lower(),
                "size_bytes": file_path.stat().st_size,
            })

    return {
        "total_documents": len(files),
        "documents": files,
    }


# Upload and process a document
@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()

    if not filename or extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX and TXT files are supported.",
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty.",
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 20 MB limit.",
        )

    documents_directory = Path(settings.DOCUMENTS_DIRECTORY)
    documents_directory.mkdir(parents=True, exist_ok=True)

    file_path = documents_directory / filename
    file_created = False

    try:
        # Create exclusively to prevent accidental overwriting.
        with file_path.open("xb") as uploaded_file:
            file_created = True
            uploaded_file.write(content)

        result = await document_service.process_document(file_path)

        return {
            "message": "Document uploaded and processed successfully.",
            **result,
        }

    except FileExistsError as error:
        raise HTTPException(
            status_code=409,
            detail="A document with this filename already exists.",
        ) from error

    except (ValueError, RuntimeError) as error:
        if file_created:
            file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception:
        if file_created:
            file_path.unlink(missing_ok=True)

        raise


# Delete a document and its stored vector chunks
@router.delete("/{filename}")
async def delete_document(filename: str):

    if (
        not filename
        or filename != Path(filename).name
        or Path(filename).suffix.lower() not in ALLOWED_EXTENSIONS
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid document filename.",
        )

    documents_directory = Path(settings.DOCUMENTS_DIRECTORY)
    file_path = documents_directory / filename

    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    try:
        deleted_chunks = vector_store.delete_by_source(filename)

        file_path.unlink()

        return {
            "message": "Document deleted successfully.",
            "filename": filename,
            "deleted_chunks": deleted_chunks,
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error
