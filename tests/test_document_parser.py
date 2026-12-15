
from app.services.document_parser import extract_text

files = [
    "tests/sample.txt",
    "tests/sample.pdf",
    "tests/sample.docx"
]

for file_path in files:

    print("\n" + "=" * 50)
    print("Testing:", file_path)

    try:
        result = extract_text(file_path)

        print("Status: SUCCESS")
        print("Extracted characters:", len(result))
        print("Content preview:", result[:300])

    except Exception as error:
        print("Status: FAILED")
        print("Error:", error)
