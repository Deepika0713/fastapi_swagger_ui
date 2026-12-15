
import sqlite3
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database location
DATABASE_PATH = BASE_DIR / "data" / "documents.db"


def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)

    # Return database rows as dictionaries
    connection.row_factory = sqlite3.Row

    # Enable foreign key support
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def create_documents_table(connection):

    connection.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            stored_filename TEXT NOT NULL UNIQUE,
            file_type TEXT NOT NULL,
            file_path TEXT NOT NULL,
            extracted_text TEXT NOT NULL,
            uploaded_by TEXT NOT NULL,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()


def create_search_index(connection):

    connection.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS documents_fts
        USING fts5(
            filename,
            content
        )
    """)

    connection.commit()


def initialize_database():

    # Ensure data directory exists
    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = get_db_connection()

    try:
        create_documents_table(connection)
        create_search_index(connection)

        print("Database initialized successfully!")

    finally:
        connection.close()



if __name__ == "__main__":
    initialize_database()
