import os
import google.generativeai as genai
from dotenv import load_dotenv
from db import get_public_collection, get_user_collection
from embed import embed_text

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

public_collection = get_public_collection()
user_collection = get_user_collection()

def retrieve(query, k=5):
    query_embedding = embed_text(query)

    public_results = public_collection.query(
        query_embeddings = [query_embedding],
        n_results=k
    )

    user_results = user_collection.query(
        query_embeddings=[query_embedding],
        n_results=k
    )

    docs = []
    metas = []

    if public_results["documents"]:
        docs.extend(public_results["documents"][0])
        metas.extend(public_results["metadatas"][0])

    if user_results["documents"]:
        docs.extend(user_results["documents"][0])
        metas.extend(user_results["metadatas"][0])

    return docs, metas

def build_prompt(question, docs):
    context = "\n\n".join(docs)

    return f"""
You are a legal research assistant.

Your task:
- Read the context carefully.
- Identify any section that answers the question.
- Extract the punishment if mentioned.
- If multiple sections appear, choose the most relevant one.
- If found something from context, then answer using it.

Context:
{context}

Question: {question}

Answer in clear English. Do not give legal advice. Cite the section number if present.
"""


def ask_gemini(prompt):
    model = genai.GenerativeModel("gemini-3-flash-preview")
    response = model.generate_content(prompt)
    return response.text

def format_sources(metas):
    sources = []
    for m in metas:
        sources.append(f"{m.get('source')} (page {m.get('page')})")
    return list(set(sources))

if __name__ == "__main__":
    while True:

        q = input("\nAsk a legal question (or 'exit'): ")
        if q.lower() == "exit":
            break

        docs, metas = retrieve(q, k=15)

        if not docs:
            print("no relevant documents found.")
            continue

        prompt = build_prompt(q, docs)
        answer = ask_gemini(prompt)
        sources = format_sources(metas)

        print("\nAnswer:\n", answer)
        print("\nSources:")
        for s in sources:
            print("-", s)