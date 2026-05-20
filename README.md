# AI Teacher

A lightweight AI-based educational content generator that runs entirely on a low-end laptop using free, local tools. Give it any topic and it automatically produces a lesson, summary, quiz, voice narration, and an educational video — no API keys, no cloud costs.

---

## What it does

| Output                      | Tool                 | Location                    |
| --------------------------- | -------------------- | --------------------------- |
| Lesson explanation          | TinyLlama via Ollama | `outputs/<name>.txt`        |
| 5-point summary             | TinyLlama via Ollama | `outputs/<name>.txt`        |
| Multiple-choice quiz (5 Qs) | TinyLlama via Ollama | `outputs/<name>.txt`        |
| Voice narration             | gTTS                 | `audio/<name>.mp3`          |
| 4 lesson slides             | Pillow               | `images/<name>_slide_*.png` |
| Educational video           | MoviePy              | `videos/<name>.mp4`         |

---

## Pipeline

```text
User topic
    │
    ▼
pipeline.py  ──────────────────────────────────────┐
    │                                               │
    ├── lesson_chain.py  ──► TinyLlama (Ollama)    │
    │       └── generate_lesson()                  │
    │       └── generate_summary()                 │
    │                                               │
    ├── quiz_chain.py    ──► TinyLlama (Ollama)    │
    │       └── generate_quiz()                    │
    │                                               │
    ├── tts.py           ──► gTTS                  │
    │       └── generate_voice_narration()         │
    │                                               │
    ├── image_generator.py ──► Pillow              │
    │       └── create_lesson_images()             │
    │             Topic · Lesson · Summary · Quiz  │
    │                                               │
    └── video_generator.py ──► MoviePy ◄───────────┘
            └── create_video_from_images_and_audio()
                    └── videos/<name>.mp4
```

---

## Prerequisites

* Python 3.9+
* Ollama installed and running
* TinyLlama pulled locally

```bash
ollama pull tinyllama
ollama serve
```

Keep `ollama serve` running in a separate terminal.

---

## Installation

```bash
git clone <your-repo-url>
cd ai-teacher

pip install -r requirements.txt
```

---

## requirements.txt

```txt
streamlit>=1.36.0
langchain>=0.2.11
langchain-ollama>=0.1.1
python-dotenv>=1.0.1
gTTS>=2.5.1
moviepy>=1.0.3
pillow>=10.4.0
requests>=2.32.3
```

---

## Configuration

Create a `.env` file:

```env
OLLAMA_MODEL=tinyllama
OLLAMA_BASE_URL=http://localhost:11434
DEFAULT_LANGUAGE=en
```

---

## Usage

### Streamlit UI

```bash
streamlit run frontend/app.py
```

Open:

```text
http://localhost:8501
```

Enter a topic and click:
`Generate Lesson`

---

### Command Line

```bash
python scripts/run_pipeline.py "Photosynthesis"
```

---

### Python API

```python
from backend.pipeline import build_lesson_package

result = build_lesson_package("Fractions")

print(result["lesson"])
print(result["video_path"])
```

---

## Project Structure

```text
ai-teacher/
├── backend/
│   ├── pipeline.py
│   ├── chains/
│   │   ├── lesson_chain.py
│   │   └── quiz_chain.py
│   ├── models/
│   │   └── ollama_client.py
│   ├── prompts/
│   │   ├── lesson_prompt.txt
│   │   ├── summary_prompt.txt
│   │   └── quiz_prompt.txt
│   └── utils/
│       ├── file_utils.py
│       ├── tts.py
│       ├── image_generator.py
│       └── video_generator.py
│
├── frontend/
│   └── app.py
│
├── scripts/
│   └── run_pipeline.py
│
├── audio/
├── images/
├── videos/
├── outputs/
├── temp/
├── requirements.txt
└── .env
```

---

## Customising Prompts

Prompt files are stored in:

```text
backend/prompts/
```

| File                 | Purpose            |
| -------------------- | ------------------ |
| `lesson_prompt.txt`  | Lesson explanation |
| `summary_prompt.txt` | Summary generation |
| `quiz_prompt.txt`    | Quiz generation    |

---

## Swapping the Model

Change model inside `.env`:

```env
OLLAMA_MODEL=tinyllama
```

Other supported models:

```env
OLLAMA_MODEL=phi3:mini
OLLAMA_MODEL=mistral
OLLAMA_MODEL=llama3.2:1b
```

Pull models using:

```bash
ollama pull <model-name>
```

---

## Changing Narration Language

```env
DEFAULT_LANGUAGE=hi
```

Examples:

```env
DEFAULT_LANGUAGE=fr
DEFAULT_LANGUAGE=de
DEFAULT_LANGUAGE=es
```

---

## Troubleshooting

### Ollama Connection Error

```text
ConnectionRefusedError
```

Run:

```bash
ollama serve
```

---

### FFmpeg Missing

MoviePy requires FFmpeg.

Install and add to PATH.

Verify:

```bash
ffmpeg -version
```

---

### Slow Generation

TinyLlama is recommended for:

* low RAM systems
* CPU-only laptops
* lightweight local inference

Typical generation time:
1–3 minutes.

---

### MoviePy Import Error

Some MoviePy versions use different import paths. Use try/except handling inside `video_generator.py`.

---

## Technologies

| Tool      | Purpose                    |
| --------- | -------------------------- |
| Ollama    | Local LLM runtime          |
| TinyLlama | Lightweight language model |
| LangChain | LLM orchestration          |
| gTTS      | Text-to-Speech             |
| Pillow    | Image generation           |
| MoviePy   | Video creation             |
| Streamlit | Frontend UI                |

---

## Goal

Build a simple AI Teacher capable of generating:

* lessons
* summaries
* quizzes
* narration
* educational videos

using free and lightweight AI tools on low-end hardware.

---

## License

MIT
