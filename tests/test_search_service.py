
import sqlite3

from app.services.search_service import search_documents


def test_search_documents():
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row

    # Create a temporary documents table.
    connection.execute("""
        CREATE TABLE documents (
            id INTEGER PRIMARY KEY,
            filename TEXT NOT NULL,
            file_type TEXT NOT NULL,
            uploaded_by TEXT NOT NULL,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create the FTS5 search index.
    connection.execute("""
        CREATE VIRTUAL TABLE documents_fts
        USING fts5(filename, content)
    """)

    # Insert sample documents.
    sample_documents = [
        (
            1,
            "fastapi_notes.pdf",
            "pdf",
            "Alice",
            "FastAPI is a Python framework for building REST APIs."
        ),
        (
            2,
            "python_guide.txt",
            "txt",
            "Bob",
            "Python supports automation and data analysis."
        ),
        (
            3,
            "authentication.docx",
            "docx",
            "Alice",
            "FastAPI supports authentication and security."
        ),
    ]

    for doc_id, filename, file_type, uploaded_by, content in sample_documents:
        connection.execute(
            """
            INSERT INTO documents
            (id, filename, file_type, uploaded_by)
            VALUES (?, ?, ?, ?)
            """,
            (doc_id, filename, file_type, uploaded_by),
        )

        connection.execute(
            """
            INSERT INTO documents_fts
            (rowid, filename, content)
            VALUES (?, ?, ?)
            """,
            (doc_id, filename, content),
        )

    connection.commit()

    # Test keyword search.
    result = search_documents(connection, "FastAPI")

    print("Search completed successfully!")
    print("Total results:", result["total_results"])

    for document in result["results"]:
        print("\nFilename:", document["filename"])
        print("Matched text:", document["snippet"])

    # Verify expected results.
    assert result["total_results"] == 2
    assert len(result["results"]) == 2

    connection.close()


if __name__ == "__main__":
    test_search_documents()
