from sentence_transformers import SentenceTransformer
import asyncio
from concurrent.futures import ThreadPoolExecutor

_model = None
_executor = ThreadPoolExecutor(max_workers=2)

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer('all-MiniLM-L6-v2')
    return _model

def chunk_text(text: str, chunk_size=500, overlap=50):
    chunks = []
    start = 0
    text = text.replace('\\n', ' ')
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            # постараемся разбить по пробелу
            last_space = text.rfind(' ', start, end)
            if last_space > start:
                end = last_space
        chunks.append(text[start:end].strip())
        start = end - overlap if end < len(text) else end
    return [c for c in chunks if len(c) > 20]

def get_embeddings_sync(texts):
    model = get_model()
    return model.encode(texts, show_progress_bar=False).tolist()

async def get_embeddings_async(texts):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(_executor, get_embeddings_sync, texts)
