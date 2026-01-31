import os
import chromadb

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(BASE_DIR, "chroma_db")

client = chromadb.PersistentClient(path=DB_DIR)

def get_public_collection():
    return client.get_or_create_collection(name="public_law_docs")

def get_user_collection():
    return client.get_or_create_collection(name="user_docs")