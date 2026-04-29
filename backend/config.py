import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = "my-psychologist-assistant"
CHROMA_PATH = os.getenv("CHROMA_PATH", "./chroma_db")
SQLITE_PATH = os.getenv("SQLITE_PATH", "./chat_history.db")
