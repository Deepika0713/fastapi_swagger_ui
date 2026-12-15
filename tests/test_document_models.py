
from datetime import datetime, timezone

from app.models import (
    DocumentMetadata,
    DocumentSearchResult,
    DocumentSearchResponse,
    DocumentUploadResponse,
    DocumentDeleteResponse,
)

document = DocumentMetadata(
    id=1,
    filename="fastapi_notes.pdf",
    file_type="pdf",
    uploaded_by="Alice",
    uploaded_at=datetime.now(timezone.utc),
)

upload_response = DocumentUploadResponse(
    message="Document uploaded successfully",
    document=document,
)

search_result = DocumentSearchResult(
    id=1,
    filename="fastapi_notes.pdf",
    file_type="pdf",
    uploaded_by="Alice",
    uploaded_at=datetime.now(timezone.utc),
    snippet="FastAPI supports authentication and REST APIs.",
)

search_response = DocumentSearchResponse(
    query="FastAPI",
    total_results=1,
    results=[search_result],
)

delete_response = DocumentDeleteResponse(
    message="Document deleted successfully",
    document_id=1,
)

print("Document models validated successfully!")
print("\nUpload response:")
print(upload_response.model_dump_json(indent=2))

print("\nSearch response:")
print(search_response.model_dump_json(indent=2))

print("\nDelete response:")
print(delete_response.model_dump_json(indent=2))
