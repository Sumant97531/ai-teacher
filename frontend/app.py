from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[1]

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.chains.lesson_chain import generate_lesson, generate_summary
from backend.chains.quiz_chain import generate_quiz
from backend.utils.file_utils import (
    OUTPUT_DIRS,
    ensure_project_dirs,
    slugify,
    timestamp,
    write_text_file,
)
from backend.utils.image_generator import create_lesson_video_slide
from backend.utils.tts import generate_voice_narration
from backend.utils.video_generator import create_video_from_images_and_audio

st.set_page_config(page_title="AI Teacher", layout="wide")

st.title("AI Teacher")
st.caption("Lesson, summary, quiz, and one synced lesson video.")

topic = st.text_input("Enter a topic", placeholder="Example: Water cycle")

generate = st.button("Generate Lesson", type="primary", use_container_width=True)

if generate:
    if not topic.strip():
        st.warning("Please enter a topic first.")
        st.stop()

    ensure_project_dirs()

    topic = topic.strip()
    base_name = f"{slugify(topic)}_{timestamp()}"

    log_box = st.empty()
    progress = st.progress(0)

    lesson_container = st.container()
    summary_container = st.container()
    quiz_container = st.container()
    video_container = st.container()

    logs: list[str] = []

    def log(message: str) -> None:
        logs.append(message)
        log_box.code("\n".join(logs))

    try:
        start = time.time()

        log("Step 1/6: Generating lesson with TinyLlama...")
        lesson = generate_lesson(topic)
        progress.progress(15)
        log("Lesson generated.")

        with lesson_container:
            st.subheader("Lesson Explanation")
            st.write(lesson)

        log("Step 2/6: Generating summary...")
        summary = generate_summary(lesson)
        progress.progress(30)
        log("Summary generated.")

        with summary_container:
            st.subheader("Summary")
            st.write(summary)

        log("Step 3/6: Generating quiz...")
        quiz = generate_quiz(lesson)
        progress.progress(45)
        log("Quiz generated.")

        with quiz_container:
            st.subheader("Quiz")
            st.write(quiz)

        log("Step 4/6: Saving text file...")
        full_text = f"""Topic: {topic}

Lesson Explanation:
{lesson}

Summary:
{summary}

Quiz:
{quiz}
"""

        text_path = write_text_file(
            OUTPUT_DIRS["outputs"] / f"{base_name}.txt",
            full_text,
        )

        progress.progress(55)
        log(f"Text saved: {text_path}")

        log("Step 5/6: Generating lesson-only audio internally...")
        audio_path = generate_voice_narration(
            lesson,
            OUTPUT_DIRS["audio"] / f"{base_name}.mp3",
            language=os.getenv("DEFAULT_LANGUAGE", "en"),
        )

        audio_path = Path(audio_path)
        progress.progress(70)
        log(f"Audio created internally: {audio_path}")

        log("Step 6/6: Creating synced lesson video...")
        video_image_paths = create_lesson_video_slide(
            lesson,
            OUTPUT_DIRS["images"],
            base_name,
        )

        video_path = create_video_from_images_and_audio(
            image_paths=video_image_paths,
            audio_path=audio_path,
            output_path=OUTPUT_DIRS["videos"] / f"{base_name}.mp4",
        )

        video_path = Path(video_path)
        progress.progress(100)
        log(f"Video created: {video_path}")

        elapsed = time.time() - start
        st.success(f"Done in {elapsed:.1f} seconds.")

        with video_container:
            st.subheader("Lesson Video")

            if video_path.exists():
                st.video(str(video_path))
                st.caption(f"Video saved at: {video_path}")
                st.caption(f"Video size: {video_path.stat().st_size / (1024 * 1024):.2f} MB")
            else:
                st.error(f"Video file not found: {video_path}")

    except Exception as exc:
        st.error(f"Error: {exc}")
        log(f"FAILED: {exc}")