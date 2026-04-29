from fastapi import APIRouter, UploadFile, File, HTTPException
import PyPDF2
import uuid
import chardet
from backend.services.embedding_service import chunk_text, get_embeddings_async
from backend.db.chroma_client import get_collection

router = APIRouter()

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    if not (file.filename.endswith('.pdf') or file.filename.endswith('.txt')):
        raise HTTPException(400, "Only PDF or TXT")
    contents = await file.read()
    if file.filename.endswith('.pdf'):
        reader = PyPDF2.PdfReader(contents)
        text = ''
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text
    else:
        # Определяем кодировку
        encoding = chardet.detect(contents)['encoding'] or 'utf-8'
        try:
            text = contents.decode(encoding)
        except:
            text = contents.decode('utf-8', errors='replace')
    if not text.strip():
        raise HTTPException(400, "Empty text")
    chunks = chunk_text(text)
    if not chunks:
        raise HTTPException(400, "No chunks")
    embeddings = await get_embeddings_async(chunks)
    ids = [str(uuid.uuid4()) for _ in chunks]
    collection = get_collection()
    # Очистим старую коллекцию перед добавлением (чтобы не было дублей)
    try:
        collection.delete(ids=collection.get()['ids'])
    except:
        pass
    collection.add(ids=ids, embeddings=embeddings, documents=chunks, metadatas=[{"source": file.filename}]*len(chunks))
    return {"status": "ok", "chunks": len(chunks), "filename": file.filename}
