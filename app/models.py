
from datetime import datetime
from pydantic import BaseModel


class DocumentMetadata(BaseModel):
    id: int
    filename: str
    file_type: str
    uploaded_by: str
    uploaded_at: datetime


class DocumentDetailResponse(DocumentMetadata):
    extracted_text: str


class DocumentSearchResult(DocumentMetadata):
    snippet: str


class DocumentSearchResponse(BaseModel):
    query: str
    total_results: int
    results: list[DocumentSearchResult]


class DocumentUploadResponse(BaseModel):
    message: str
    document: DocumentMetadata


class DocumentDeleteResponse(BaseModel):
    message: str
    document_id: int
