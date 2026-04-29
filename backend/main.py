from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from backend.services.llm_service import query_llm
from backend.db.sqlite_crud import init_db, create_session, add_message, get_messages, update_session_title, get_all_sessions
from backend.utils.logging import setup_logging
from backend.db.chroma_client import get_collection
from backend.services.embedding_service import get_embeddings_async
from backend.routes.upload import router as upload_router

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
setup_logging()
init_db()
app.include_router(upload_router)

class ChatReq(BaseModel):
    message: str
    session_id: Optional[int] = None

class ChatResp(BaseModel):
    response: str
    session_id: int

@app.post("/api/chat", response_model=ChatResp)
async def chat(req: ChatReq):
    collection = get_collection()
    context = ""
    if collection.count() > 0:
        query_emb = await get_embeddings_async([req.message])
        results = collection.query(query_embeddings=query_emb, n_results=3)
        if results['documents'] and results['documents'][0]:
            context = "\\n---\\n".join(results['documents'][0])
    if req.session_id is None:
        session_id = create_session()
    else:
        session_id = req.session_id
    add_message(session_id, "user", req.message)
    history = get_messages(session_id, limit=5)[:-1]
    history_str = "\\n".join([f"{'Пользователь' if m['role']=='user' else 'Ассистент'}: {m['content']}" for m in history])
    
    if context:
        prompt = f"Ты — русскоязычный ассистент. Отвечай, используя информацию из контекста. Если ответа нет в контексте, скажи честно.\\n\\nКонтекст:\\n{context}\\n\\nИстория:\\n{history_str}\\n\\nВопрос: {req.message}\\n\\nОтвет:"
    else:
        prompt = f"Ты — психолог-друг. Отвечай так, как будто ты рядом. На приветствие отвечай коротко и тепло. Если человек рассказывает о проблеме, дай развёрнутый поддерживающий ответ. Отвечай только на русском, без английских слов.\\n\\nИстория диалога:\\n{history_str}\\n\\nПользователь: {req.message}\\n\\nТвой ответ:"
    
    reply = await query_llm(prompt)
    add_message(session_id, "assistant", reply)
    if len(get_messages(session_id)) == 2:
        update_session_title(session_id, req.message[:30])
    return ChatResp(response=reply, session_id=session_id)

@app.get("/api/sessions")
def get_sessions():
    return get_all_sessions()

@app.get("/api/sessions/{session_id}/messages")
def get_session_messages(session_id: int):
    return get_messages(session_id)
