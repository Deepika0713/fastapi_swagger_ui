
from pathlib import Path

from pypdf import PdfReader
from docx import Document

def extract_pdf_text(file_path: str) -> str:

    reader = PdfReader(file_path)

    extracted_text = []

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            extracted_text.append(page_text)

    return "\n".join(extracted_text)


def extract_docx_text(file_path: str) -> str:

    doc = Document(file_path)

    extracted_text = []

    for paragraph in doc.paragraphs:
        if paragraph.text.strip():
            extracted_text.append(paragraph.text)

    return "\n".join(extracted_text)


def extract_txt_text(file_path: str) -> str:

    path = Path(file_path)

    return path.read_text(
        encoding="utf-8",
        errors="replace"
    )


def extract_text(file_path: str) -> str:

    path = Path(file_path)

    if not path.exists() or not path.is_file():
        raise FileNotFoundError("Document not found")

    extension = path.suffix.lower()

    if extension == ".pdf":
        text = extract_pdf_text(str(path))

    elif extension == ".docx":
        text = extract_docx_text(str(path))

    elif extension == ".txt":
        text = extract_txt_text(str(path))

    else:
        raise ValueError("Unsupported document format")

    # Remove unnecessary whitespace
    text = text.strip()

    if not text:
        raise ValueError(
            "No readable text found in the document"
        )

    return text


def extract_text(file_path: str) -> str:

    path = Path(file_path)

    if not path.exists() or not path.is_file():
        raise FileNotFoundError("Document not found")

    extension = path.suffix.lower()

    try:
        if extension == ".pdf":
            text = extract_pdf_text(str(path))

        elif extension == ".docx":
            text = extract_docx_text(str(path))

        elif extension == ".txt":
            text = extract_txt_text(str(path))

        else:
            raise ValueError("Unsupported document format")

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(
            f"Unable to process document: {error}"
        ) from error

    text = text.strip()

    if not text:
        raise ValueError(
            "Document contains no readable text"
        )

    return text
