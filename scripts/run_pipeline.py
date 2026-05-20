# scripts/run_pipeline.py
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Make project root importable when run as  python scripts/run_pipeline.py
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.pipeline import build_lesson_package


def main() -> None:
    parser = argparse.ArgumentParser(
        description="AI Teacher — generate a full lesson package from the command line.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python scripts/run_pipeline.py 'Photosynthesis'\n"
            "  python scripts/run_pipeline.py 'How does gravity work?'"
        ),
    )
    parser.add_argument("topic", help="The topic to teach.")
    args = parser.parse_args()

    try:
        result = build_lesson_package(args.topic)
    except (ValueError, RuntimeError) as exc:
        print(f"\n[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)

    print("\n── Lesson package ready ─────────────────────────")
    print(f"  Text   : {result['text_path']}")
    print(f"  Audio  : {result['audio_path']}")
    print(f"  Video  : {result['video_path']}")
    print(f"  Slides : {len(result['image_paths'])} PNGs in images/")


if __name__ == "__main__":
    main()