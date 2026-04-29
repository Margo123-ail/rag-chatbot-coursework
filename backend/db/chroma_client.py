import chromadb
from chromadb.config import Settings

_client = None

def get_client():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path="./chroma_db")
    return _client

def get_collection(name="knowledge"):
    client = get_client()
    try:
        return client.get_collection(name)
    except:
        return client.create_collection(name)
