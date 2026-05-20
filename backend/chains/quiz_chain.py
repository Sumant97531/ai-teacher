from __future__ import annotations

from pathlib import Path

from langchain_core.prompts import PromptTemplate

from backend.models.ollama_client import get_llm

PROMPT_DIR = Path(__file__).resolve().parents[1] / "prompts"


def generate_quiz(lesson: str) -> str:
    prompt_text = (PROMPT_DIR / "quiz_prompt.txt").read_text(encoding="utf-8")
    prompt = PromptTemplate.from_template(prompt_text)
    chain = prompt | get_llm(temperature=0.2)
    return chain.invoke({"lesson": lesson}).strip()