import pymupdf
import os
from chunk import chunk_text


def load_documents():
    chunks = []

    for filename in os.listdir("manuals"):
        filepath = os.path.join("manuals", filename)

        if filename.lower().endswith(".pdf") and os.path.isfile(filepath):

            with pymupdf.open(filepath) as document:

                for i in range(len(document)):
                    page = document[i]
                    text = page.get_text()

                    page_chunks = chunk_text(text)

                    for chunk in page_chunks:
                        if not chunk.strip():
                            continue

                        chunks.append({
                            "source": filename,
                            "page": i + 1,
                            "text": chunk
                        })

    return chunks


if __name__ == "__main__":
    chunks = load_documents()

    print(f"Total chunks: {len(chunks)}")
    print(chunks[-1])