
import uuid
import sqlite3
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi import Depends, HTTPException, Query
from fastapi.responses import FileResponse

from app.auth import get_current_user
from app.models import (
    DocumentMetadata,
    DocumentDetailResponse,
    DocumentSearchResponse,
)
from app.services.search_service import search_documents
from app.auth import require_role
from app.database import get_db_connection
from app.models import DocumentUploadResponse
from app.services.document_parser import extract_text


router = APIRouter(prefix="/documents", tags=["Documents"])

BASE_DIR = Path(__file__).resolve().parent.parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    file: UploadFile = File(...),
    admin_user: dict = Depends(require_role("admin")),
):
    # 1. Validate the filename and extension.
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required",
        )

    original_filename = Path(file.filename).name
    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX and TXT files are supported",
        )

    # 2. Create a unique internal filename.
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid.uuid4().hex}{extension}"
    file_path = UPLOAD_DIR / stored_filename

    file_size = 0
    connection = None
    saved_file = False

    try:
        # 3. Save the file in chunks and enforce the size limit.
        with file_path.open("wb") as destination:
            saved_file = True

            while True:
                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                file_size += len(chunk)

                if file_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File size cannot exceed 10 MB",
                    )

                destination.write(chunk)

        if file_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty",
            )

        # 4. Extract text from the uploaded document.
        extracted_text = extract_text(str(file_path))

        # 5. Insert metadata and searchable content.
        connection = get_db_connection()

        cursor = connection.execute(
            """
            INSERT INTO documents (
                filename,
                stored_filename,
                file_type,
                file_path,
                extracted_text,
                uploaded_by
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                original_filename,
                stored_filename,
                extension.lstrip("."),
                str(file_path),
                extracted_text,
                admin_user["username"],
            ),
        )

        document_id = cursor.lastrowid

        # 6. Add the same document ID to the FTS5 index.
        connection.execute(
            """
            INSERT INTO documents_fts (rowid, filename, content)
            VALUES (?, ?, ?)
            """,
            (document_id, original_filename, extracted_text),
        )

        connection.commit()

        # 7. Return only public document metadata.
        return {
            "message": "Document uploaded successfully",
            "document": {
                "id": document_id,
                "filename": original_filename,
                "file_type": extension.lstrip("."),
                "uploaded_by": admin_user["username"],
                "uploaded_at": connection.execute(
                    "SELECT uploaded_at FROM documents WHERE id = ?",
                    (document_id,),
                ).fetchone()["uploaded_at"],
            },
        }

    except HTTPException:
        if connection:
            connection.rollback()
        if saved_file:
            file_path.unlink(missing_ok=True)
        raise

    except ValueError as error:
        if connection:
            connection.rollback()
        if saved_file:
            file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        if connection:
            connection.rollback()
        if saved_file:
            file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="Unable to upload document",
        ) from error

    finally:
        if connection:
            connection.close()
        await file.close()

@router.get("", response_model=list[DocumentMetadata])
def list_documents(
    limit: int = Query(default=10, ge=1, le=50),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
):
    connection = get_db_connection()

    try:
        rows = connection.execute(
            """
            SELECT id, filename, file_type, uploaded_by, uploaded_at
            FROM documents
            ORDER BY id DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()

@router.get("/search", response_model=DocumentSearchResponse)
def search_documents_api(
    q: str = Query(..., min_length=1, max_length=200),
    limit: int = Query(default=10, ge=1, le=50),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
):
    connection = get_db_connection()

    try:
        result = search_documents(
            connection=connection,
            query=q,
            limit=limit,
            offset=offset,
        )

        return {
            "query": q,
            "total_results": result["total_results"],
            "results": result["results"],
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    finally:
        connection.close()


@router.get(
    "/{document_id}",
    response_model=DocumentDetailResponse,
)
def get_document(
    document_id: int,
    current_user: dict = Depends(get_current_user),
):
    connection = get_db_connection()

    try:
        row = connection.execute(
            """
            SELECT
                id,
                filename,
                file_type,
                uploaded_by,
                uploaded_at,
                extracted_text
            FROM documents
            WHERE id = ?
            """,
            (document_id,),
        ).fetchone()

        if row is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found",
            )

        return dict(row)

    finally:
        connection.close()


@router.get("/{document_id}/download")
def download_document(
    document_id: int,
    current_user: dict = Depends(get_current_user),
):
    connection = get_db_connection()

    try:
        row = connection.execute(
            """
            SELECT filename, file_path
            FROM documents
            WHERE id = ?
            """,
            (document_id,),
        ).fetchone()

        if row is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found",
            )

        file_path = Path(row["file_path"])

        if not file_path.is_file():
            raise HTTPException(
                status_code=404,
                detail="Original document file not found",
            )

        return FileResponse(
            path=file_path,
            filename=row["filename"],
            media_type="application/octet-stream",
        )

    finally:
        connection.close()


@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    admin_user: dict = Depends(require_role("admin")),
):
    connection = get_db_connection()
    file_path = None

    try:
        row = connection.execute(
            """
            SELECT file_path
            FROM documents
            WHERE id = ?
            """,
            (document_id,),
        ).fetchone()

        if row is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found",
            )

        file_path = Path(row["file_path"])

        # Remove the search index entry.
        connection.execute(
            "DELETE FROM documents_fts WHERE rowid = ?",
            (document_id,),
        )

        # Remove the metadata record.
        connection.execute(
            "DELETE FROM documents WHERE id = ?",
            (document_id,),
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    # Remove the original file after the database transaction.
    try:
        file_path.unlink(missing_ok=True)
    except OSError:
        raise HTTPException(
            status_code=500,
            detail="Document record deleted, but original file cleanup failed",
        )

    return {
        "message": "Document deleted successfully",
        "document_id": document_id,
    }
