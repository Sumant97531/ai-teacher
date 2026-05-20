from __future__ import annotations

from pathlib import Path

from langchain_core.prompts import PromptTemplate

from backend.models.ollama_client import get_llm

PROMPT_DIR = Path(__file__).resolve().parents[1] / "prompts"


def _load_prompt(name: str) -> str:
    return (PROMPT_DIR / name).read_text(encoding="utf-8")


def _limit_words(text: str, max_words: int = 90) -> str:
    words = text.replace("\n", " ").split()
    return " ".join(words[:max_words]).strip()


def generate_lesson(topic: str) -> str:
    prompt = PromptTemplate.from_template(_load_prompt("lesson_prompt.txt"))
    chain = prompt | get_llm(temperature=0.1)
    lesson = chain.invoke({"topic": topic}).strip()
    return _limit_words(lesson, 90)


def generate_summary(lesson: str) -> str:
    prompt = PromptTemplate.from_template(_load_prompt("summary_prompt.txt"))
    chain = prompt | get_llm(temperature=0.1)
    return chain.invoke({"lesson": lesson}).strip()