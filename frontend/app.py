import streamlit as st
import requests

API_URL = "http://localhost:8000"
st.set_page_config(page_title="AI Assistant", layout="wide")
st.title("🤖 AI-ассистент с RAG")

if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "active_file" not in st.session_state:
    st.session_state.active_file = None

def load_sessions():
    try:
        r = requests.get(f"{API_URL}/api/sessions")
        return r.json() if r.status_code == 200 else []
    except:
        return []

def load_messages(session_id):
    try:
        r = requests.get(f"{API_URL}/api/sessions/{session_id}/messages")
        if r.status_code == 200:
            return r.json()
    except:
        pass
    return []

with st.sidebar:
    st.header("📂 Диалоги")
    if st.button("➕ Новый диалог"):
        st.session_state.session_id = None
        st.session_state.messages = []
        st.rerun()
    sessions = load_sessions()
    for sess in sessions:
        if st.button(f"💬 {sess['title'][:30]}", key=sess['id']):
            st.session_state.session_id = sess['id']
            st.session_state.messages = load_messages(sess['id'])
            st.rerun()
    st.header("📚 Загрузка базы знаний")
    uploaded_file = st.file_uploader("PDF или TXT", type=["pdf","txt"])
    if uploaded_file:
        files = {"file": uploaded_file}
        r = requests.post(f"{API_URL}/upload", files=files)
        if r.status_code == 200:
            data = r.json()
            st.session_state.active_file = data["filename"]
            st.success(f"Загружено: {data['filename']}, {data['chunks']} чанков")
        else:
            st.error("Ошибка загрузки")
    st.divider()
    if st.session_state.active_file:
        st.info(f"📁 База знаний активна: **{st.session_state.active_file}**")
    else:
        st.warning("📁 База знаний не загружена")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

if prompt := st.chat_input("Ваш вопрос"):
    with st.chat_message("user"):
        st.write(prompt)
    payload = {"message": prompt}
    if st.session_state.session_id:
        payload["session_id"] = st.session_state.session_id
    with st.chat_message("assistant"):
        with st.spinner("Думаю..."):
            r = requests.post(f"{API_URL}/api/chat", json=payload)
            if r.status_code == 200:
                data = r.json()
                st.session_state.session_id = data["session_id"]
                st.session_state.messages.append({"role": "user", "content": prompt})
                st.session_state.messages.append({"role": "assistant", "content": data["response"]})
                st.write(data["response"])
            else:
                st.error("Ошибка")
    st.rerun()
