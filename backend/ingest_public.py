import os
from pypdf import PdfReader
from db import get_public_collection
from embed import embed_batch
from chunking import chunk_text

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "data", "public_law")

collection = get_public_collection()

def ingest_pdf(path):

    reader = PdfReader(path)
    filename = os.path.basename(path)

    for page_num, page in enumerate(reader.pages):
        text = page.extract_text()
        if not text:
            continue

        chunks = chunk_text(text)

        embeddings = embed_batch(chunks)

        ids = [f"{filename}_{page_num}_{i}" for i in range(len(chunks))]
        metadatas = [
            {
                "source": filename,
                "page": page_num,
                "type": "public_law"
            }
            for _ in chunks
        ]

        collection.add(
            documents = chunks,
            embeddings = embeddings,
            ids = ids,
            metadatas = metadatas
        )

def main():
    for file in os.listdir(DATA_DIR):
        if file.endswith(".pdf"):
            path = os.path.join(DATA_DIR, file)
            print("Ingesting:", file)
            ingest_pdf(path)

    print("Public law ingestion complete")


if __name__ == "__main__":
    main()