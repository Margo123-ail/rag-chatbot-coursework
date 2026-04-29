import httpx
from backend.config import OLLAMA_URL, OLLAMA_MODEL
from backend.utils.logging import get_logger

logger = get_logger(__name__)

async def query_llm(prompt: str, temperature: float = 0.7) -> str:
    url = f"{OLLAMA_URL}/api/generate"
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": temperature}
    }
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            return data.get("response", "").strip()
    except Exception as e:
        logger.error(f"Ollama error: {e}")
        return "Извините, ошибка при обращении к модели."
