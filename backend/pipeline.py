

# backend/pipeline.py
from __future__ import annotations

import os
from dotenv import load_dotenv

from backend.chains.lesson_chain import generate_lesson, generate_summary
from backend.chains.quiz_chain import generate_quiz
from backend.utils.file_utils import (
    OUTPUT_DIRS,
    cleanup_partial,
    ensure_project_dirs,
    slugify,
    timestamp,
    write_text_file,
)
from backend.utils.image_generator import create_lesson_images, create_video_slides
from backend.utils.tts import generate_voice_narration
from backend.utils.video_generator import create_video_from_images_and_audio

load_dotenv()


def build_lesson_package(topic: str) -> dict:
    """Run the full AI Teacher pipeline for one topic.

    Steps
    ─────
    1  Generate lesson   → TinyLlama via Ollama
    2  Generate summary  → TinyLlama via Ollama
    3  Generate quiz     → TinyLlama via Ollama
    4  Save text file    → outputs/<base>.txt
    5  Voice narration   → gTTS (online) or pyttsx3 (offline fallback)
    6  Slide images      → 4 PNG slides + 3 video-only slides via Pillow
    7  Assemble video    → MP4 via MoviePy (3-slide narrated video)

    Returns dict
    ────────────
    topic, lesson, summary, quiz,
    text_path, audio_path,
    image_paths   (list[str] — all 4 display slides),
    video_path

    Raises
    ──────
    ValueError    topic is blank
    RuntimeError  Ollama unreachable or ffmpeg missing
    """
    topic = topic.strip()
    if not topic:
        raise ValueError("Topic cannot be empty.")

    ensure_project_dirs()
    base = f"{slugify(topic)}_{timestamp()}"

    try:
        # ── 1. Lesson ─────────────────────────────────────────────────────
        print(f"[1/7] Generating lesson  →  {topic}")
        lesson = generate_lesson(topic)

        # ── 2. Summary ────────────────────────────────────────────────────
        print("[2/7] Generating summary …")
        summary = generate_summary(lesson)

        # ── 3. Quiz ───────────────────────────────────────────────────────
        print("[3/7] Generating quiz …")
        quiz = generate_quiz(lesson)

        # ── 4. Text file ──────────────────────────────────────────────────
        print("[4/7] Saving transcript …")
        text_path = write_text_file(
            OUTPUT_DIRS["outputs"] / f"{base}.txt",
            f"Topic: {topic}\n\n"
            f"Lesson:\n{lesson}\n\n"
            f"Summary:\n{summary}\n\n"
            f"Quiz:\n{quiz}\n",
        )

        # ── 5. Narration ──────────────────────────────────────────────────
        print("[5/7] Generating voice narration …")
        narration = f"{topic}. {lesson} Here is a quick summary. {summary}"
        audio_path = generate_voice_narration(
            narration,
            OUTPUT_DIRS["audio"] / f"{base}.mp3",
            language=os.getenv("DEFAULT_LANGUAGE", "en"),
        )

        # ── 6. Slides ─────────────────────────────────────────────────────
        print("[6/7] Creating slide images …")
        image_paths  = create_lesson_images(topic, lesson, summary, quiz,
                                            OUTPUT_DIRS["images"], base)
        video_slides = create_video_slides(topic, lesson, summary,
                                           OUTPUT_DIRS["images"], base)

        # ── 7. Video ──────────────────────────────────────────────────────
        print("[7/7] Assembling video …")
        video_path = create_video_from_images_and_audio(
            video_slides,
            audio_path,
            OUTPUT_DIRS["videos"] / f"{base}.mp4",
        )

    except Exception:
        cleanup_partial(base)   # remove partial files so retry starts clean
        raise

    print("[DONE] ✓ Lesson package ready.")

    return {
        "topic":       topic,
        "lesson":      lesson,
        "summary":     summary,
        "quiz":        quiz,
        "text_path":   str(text_path),
        "audio_path":  str(audio_path),
        "image_paths": [str(p) for p in image_paths],
        "video_path":  str(video_path),
    }


if __name__ == "__main__":
    t = input("Enter lesson topic: ").strip()
    r = build_lesson_package(t)
    print(f"\nText  : {r['text_path']}")
    print(f"Audio : {r['audio_path']}")
    print(f"Video : {r['video_path']}")