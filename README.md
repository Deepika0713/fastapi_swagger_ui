# FastAPI Document Search API

A secure REST API built using FastAPI that supports JWT authentication, role-based access control, document uploads, text extraction and full-text keyword search.

## Features

- JWT-based authentication.
- Role-Based Access Control (RBAC).
- Password hashing using Argon2.
- Existing item CRUD operations.
- Upload PDF, DOCX and TXT documents.
- Extract text from uploaded documents.
- Store document metadata and extracted content using SQLite.
- Full-text keyword search using SQLite FTS5.
- List, view and download uploaded documents.
- Admin-only document upload and deletion.
- Interactive API documentation using Swagger UI.

## Technology Stack

- Python
- FastAPI
- SQLite
- SQLite FTS5
- Pydantic
- PyJWT
- Argon2
- pypdf
- python-docx

## Project Structure

```text
app/
├── main.py
├── auth.py
├── database.py
├── models.py
├── routes/
│   └── documents.py
└── services/
    ├── document_parser.py
    └── search_service.py

data/
uploads/
tests/
requirements.txt
openapi.yaml
```

## Installation

Clone the repository:

```bash
git clone https://github.com/Deepika0713/fastapi_swagger_ui.git
cd fastapi_swagger_ui
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Initialize the document database if necessary:

```bash
python -m app.database
```

Run the application:

```bash
uvicorn app.main:app --reload
```

## API Documentation

Open Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## Document API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/documents/upload` | Upload a document |
| GET | `/documents` | List documents |
| GET | `/documents/search` | Search document contents |
| GET | `/documents/{document_id}` | Retrieve document details |
| GET | `/documents/{document_id}/download` | Download document |
| DELETE | `/documents/{document_id}` | Delete document |

## Storage

- Original uploaded files are stored in `uploads/`.
- Document metadata and extracted text are stored in `data/documents.db`.
- Searchable document content is indexed using SQLite FTS5.

## Access Control

- Authenticated users can list, search, view and download documents.
- Admin users can upload and delete documents.

## Limitations

- Scanned PDFs requiring OCR are not supported in the current version.
- Search uses keyword-based full-text indexing rather than semantic search.
- SQLite is used for local metadata and search storage.

## Future Enhancements

- OCR support for scanned documents.
- Semantic search using embeddings.
- Vector database integration.
- AI-powered question answering over uploaded documents.
- Document-level access permissions.

## License

Add your chosen project license here.
