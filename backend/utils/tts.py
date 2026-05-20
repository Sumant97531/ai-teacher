from __future__ import annotations

import os
from pathlib import Path


def generate_voice_narration(text: str, output_path: Path, language: str = "en") -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    use_offline = os.getenv("USE_OFFLINE_TTS", "false").lower() == "true"

    if not use_offline:
        try:
            return _gtts(text, output_path, language)
        except Exception as error:
            print(f"[TTS] gTTS failed: {error}")
            print("[TTS] Falling back to offline pyttsx3.")

    return _pyttsx3(text, output_path)


def _gtts(text: str, output_path: Path, language: str) -> Path:
    from gtts import gTTS

    tts = gTTS(text=text, lang=language, slow=False)
    tts.save(str(output_path))
    return output_path


def _pyttsx3(text: str, output_path: Path) -> Path:
    import pyttsx3

    wav_path = output_path.with_suffix(".wav")

    engine = pyttsx3.init()
    engine.setProperty("rate", 155)
    engine.setProperty("volume", 1.0)
    engine.save_to_file(text, str(wav_path))
    engine.runAndWait()
    engine.stop()

    return wav_path