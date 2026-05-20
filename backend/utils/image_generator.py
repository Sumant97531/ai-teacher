from __future__ import annotations

import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SLIDE_SIZE = (1280, 720)
BG_COLORS = ["#f7f3e8", "#e9f3f5", "#f2edf7", "#eef5e9"]
TEXT_COLOR = "#1f2933"
ACCENT_COLOR = "#2563eb"


def _font(size: int, bold: bool = False):
    candidates = [
        "arialbd.ttf" if bold else "arial.ttf",
        "Calibri Bold.ttf" if bold else "calibri.ttf",
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
    ]

    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue

    return ImageFont.load_default()


def _draw_wrapped(draw, text: str, xy: tuple[int, int], font, width: int, line_gap: int) -> None:
    x, y = xy

    for paragraph in text.splitlines():
        wrapped = textwrap.wrap(paragraph.strip(), width=width) or [""]

        for line in wrapped:
            draw.text((x, y), line, fill=TEXT_COLOR, font=font)
            y += line_gap

        y += line_gap // 2


def create_slide(title: str, body: str, output_path: Path, bg_color: str) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    image = Image.new("RGB", SLIDE_SIZE, bg_color)
    draw = ImageDraw.Draw(image)

    title_font = _font(54, bold=True)
    body_font = _font(34)
    footer_font = _font(24)

    draw.rectangle((0, 0, 1280, 18), fill=ACCENT_COLOR)
    draw.text((72, 72), title[:42], fill=TEXT_COLOR, font=title_font)
    draw.line((72, 150, 1208, 150), fill="#c7d2fe", width=3)

    _draw_wrapped(
        draw,
        body[:1000],
        (72, 190),
        body_font,
        width=54,
        line_gap=46,
    )

    draw.text((72, 660), "AI Teacher Generated Lesson", fill="#52606d", font=footer_font)

    image.save(output_path)
    return output_path


def create_lesson_video_slide(
    lesson: str,
    output_dir: Path,
    base_name: str,
) -> list[Path]:
    path = output_dir / f"{base_name}_lesson_video_slide.png"

    slide_path = create_slide(
        title="Lesson Explanation",
        body=lesson,
        output_path=path,
        bg_color=BG_COLORS[0],
    )

    return [slide_path]