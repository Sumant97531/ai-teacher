from __future__ import annotations

import os

from dotenv import load_dotenv
from langchain_ollama import OllamaLLM

load_dotenv()


def get_llm(temperature: float = 0.3) -> OllamaLLM:
    return OllamaLLM(
        model=os.getenv("OLLAMA_MODEL", "tinyllama"),
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        temperature=temperature,
    )