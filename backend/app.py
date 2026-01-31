from fastapi import FastAPI, UploadFile, File

import os
import shutil

from db import get_public_collection, get_user_collection
from embed import embed_batch, embed_text
from chunking import chunk_text
from query import build_prompt, ask_gemini

app = FastAPI()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "..", "data", "user_uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

public_collection = get_public_collection()
user_collection = get_user_collection()

@app.post("/ask")
def ask(question: str):
    from query import retrieve

    docs, metas = retrieve(question)

    if not docs:
        return {"answer": "Not found anything useful.", "source": []}
    
    prompt = build_prompt(question, docs)
    answer = ask_gemini(prompt)

    sources = list(set(
        f"{m.get('source')} (page {m.get('page')})"
        for m in metas
    ))

    return {
        "answer": answer,
        "sources": sources
    }

@app.post("/upload")
def upload(file: UploadFile = File(...)):
    filepath = os.path.join(UPLOAD_DIR, file.filename)

    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    from pypdf import PdfReader

    reader = PdfReader(filepath)
    filename = file.filename

    for page_num, page in enumerate(reader.pages):
        text = page.extract_text()
        if not text:
            continue

        chunks = chunk_text(text)
        embeddings = embed_batch(chunks)

        ids = [f"{filename}_{page_num}_{i}"  for i in range(len(chunks))]
        metadatas = [
            {"source": filename, "page": page_num, "type": "user_doc"}
            for _ in chunks
        ]

        user_collection.add(
            documents=chunks,
            embeddings=embeddings,
            ids=ids,
            metadatas=metadatas
        )

        return {"statues": "uploaded and indexed"}