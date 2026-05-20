from __future__ import annotations

from pathlib import Path

from moviepy import AudioFileClip, ImageClip, concatenate_videoclips


def create_video_from_images_and_audio(
    image_paths: list[Path],
    audio_path: Path,
    output_path: Path,
) -> Path:
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    if not image_paths:
        raise ValueError("No image slides were provided.")

    missing_images = [path for path in image_paths if not path.exists()]

    if missing_images:
        raise FileNotFoundError(f"Missing slide images: {missing_images}")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    audio = AudioFileClip(str(audio_path))
    audio_duration = float(audio.duration)

    if audio_duration <= 0:
        audio.close()
        raise RuntimeError("Audio duration is zero.")

    slide_duration = audio_duration / len(image_paths)
    clips = []
    video = None

    try:
        for image_path in image_paths:
            clip = (
                ImageClip(str(image_path))
                .with_duration(slide_duration)
                .with_fps(24)
            )
            clips.append(clip)

        video = concatenate_videoclips(clips, method="compose")
        video = video.with_duration(audio_duration)
        video = video.with_audio(audio)

        video.write_videofile(
            str(output_path),
            fps=24,
            codec="libx264",
            audio_codec="aac",
            audio_bitrate="128k",
            audio=True,
            ffmpeg_params=[
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-shortest",
            ],
            logger=None,
        )

    finally:
        if video is not None:
            video.close()

        audio.close()

        for clip in clips:
            clip.close()

    return output_path