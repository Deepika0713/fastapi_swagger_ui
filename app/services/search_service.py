
import re
import sqlite3


def prepare_search_query(query: str) -> str:
    """
    Convert user input into a safe FTS5 search expression.
    Searches for any of the supplied words.
    """
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty")

    if len(query) > 200:
        raise ValueError("Search query cannot exceed 200 characters")

    # Extract words and ignore FTS5 operators or special syntax.
    words = re.findall(r"\w+", query, flags=re.UNICODE)

    if not words:
        raise ValueError("Search query must contain searchable words")

    # Quote each word so it is treated as a search term.
    return " OR ".join(f'"{word}"' for word in words)


def search_documents(
    connection: sqlite3.Connection,
    query: str,
    limit: int = 10,
    offset: int = 0,
) -> dict:
    """
    Search document filenames and extracted content using SQLite FTS5.
    Returns the total number of matches and a paginated result list.
    """
    if not 1 <= limit <= 50:
        raise ValueError("Limit must be between 1 and 50")

    if offset < 0:
        raise ValueError("Offset cannot be negative")

    search_expression = prepare_search_query(query)

    count_sql = """
        SELECT COUNT(*)
        FROM documents_fts
        WHERE documents_fts MATCH ?
    """

    results_sql = """
        SELECT
            d.id,
            d.filename,
            d.file_type,
            d.uploaded_by,
            d.uploaded_at,
            snippet(
                documents_fts,
                1,
                '[',
                ']',
                '...',
                20
            ) AS snippet
        FROM documents_fts
        JOIN documents AS d
            ON d.id = documents_fts.rowid
        WHERE documents_fts MATCH ?
        ORDER BY rank
        LIMIT ? OFFSET ?
    """

    total_results = connection.execute(
        count_sql, (search_expression,)
    ).fetchone()[0]

    rows = connection.execute(
        results_sql,
        (search_expression, limit, offset),
    ).fetchall()

    return {
        "total_results": total_results,
        "results": [dict(row) for row in rows],
    }
