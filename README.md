# 🎬 VidForge — Open-Source AI Video Generator

> **One brief in. Publish-ready video out. Free. Open-source.**
> The open-source alternative to VidRush.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-green.svg)](https://python.org)

---

## What is VidForge?

VidForge generates complete, publish-ready videos from a single text brief. Like having a scriptwriter, voice artist, motion designer, editor, and sound designer — all in one open-source tool.

```bash
# One command → Complete video
vidforge "The rise and fall of Nokia" --style documentary --lang telugu

# 60 seconds later: a publish-ready MP4 with voiceover, visuals, music, and captions.
```

---

## ✨ Features

| Feature | VidForge | VidRush |
|---------|----------|---------|
| **Price** | Free (MIT) | $$$ (paid plans) |
| **Open source** | ✅ | ❌ |
| **Multi-language** | ✅ Telugu-first, any language | Limited |
| **Style presets** | 5 built-in + custom YAML | Limited |
| **Custom voices** | ElevenLabs, Edge TTS, macOS | Proprietary |
| **Offline mode** | ✅ (local LLM + TTS) | ❌ |
| **Self-hosted** | ✅ | ❌ |
| **API** | ✅ Python library | ❌ |

---

## 🚀 Quick Start

```bash
# Install
git clone https://github.com/yaddanab/vidforge.git
cd vidforge
pip install -e .

# Set API keys (optional — works without them too)
export OPENAI_API_KEY="sk-..."
export ELEVENLABS_API_KEY="..."

# Generate your first video
python3 -m vidforge.cli "3 life lessons from Atomic Habits" --style explainer --lang telugu
```

---

## 🎨 Style Presets

```bash
python3 -m vidforge.cli --list-styles
```

| Style | Description | Best For |
|-------|-------------|----------|
| `documentary` | Cinematic, dark, narrative | History, geopolitics, stories |
| `explainer` | Clean, educational, slide-based | Book summaries, tutorials |
| `shorts` | Vertical, fast-paced, captioned | YouTube Shorts, Reels, TikTok |
| `true-crime` | Dark, tense, suspenseful | Crime documentaries |
| `facts` | Energetic, colorful, punchy | Bright Side style, listicles |

---

## 📖 Usage

### CLI

```bash
# Basic
python3 -m vidforge.cli "Topic" --style documentary --lang telugu

# Shorts (vertical)
python3 -m vidforge.cli "One shocking fact" --style shorts --lang telugu --duration 60

# Dry run (preview without generating)
python3 -m vidforge.cli "Topic" --style explainer --dry-run

# List everything
python3 -m vidforge.cli --list-styles
python3 -m vidforge.cli --list-languages
```

### Python Library

```python
from vidforge import VidForge

vf = VidForge()

# Generate a video
video_path = vf.generate(
    brief="The rise and fall of Blackberry",
    style="documentary",
    language="telugu",
    duration=600  # 10 minutes
)

print(f"Video ready: {video_path}")
```

### Custom Styles

Create your own style in `configs/my-style.yaml`:

```yaml
name: my-style
description: "My custom video style"
colors:
  bg: [10, 15, 30]
  primary: [255, 255, 255]
  accent: [100, 200, 255]
music_genre: lofi
pacing: medium
transitions: fade
captions: true
aspect_ratio: "16:9"
fps: 30
bitrate: "16M"
```

---

## 🛠️ How It Works

```
BRIEF → SCRIPT → VOICEOVER → VISUALS → MUSIC → COMPOSE → EXPORT
         (OpenAI)  (ElevenLabs)  (Pillow)   (Free)  (MoviePy)  (MP4)
```

| Phase | Description | Fallback (no API) |
|-------|-------------|-------------------|
| **Script** | AI generates structured script with scenes | Template-based fallback |
| **Voiceover** | Natural TTS in any language | macOS `say` command |
| **Visuals** | Scene cards with branding, colors | Generated PNG slides |
| **Music** | Genre-matched background music | None |
| **Compose** | Assembles video with transitions | Requires FFmpeg |

All fallbacks work offline — no API keys required for basic video generation.

---

## 📁 Project Structure

```
vidforge/
├── vidforge/
│   ├── __init__.py      # Core engine
│   └── cli.py           # Command-line interface
├── configs/             # Style presets
│   ├── documentary.yaml
│   ├── explainer.yaml
│   ├── shorts.yaml
│   ├── true-crime.yaml
│   └── facts.yaml
├── pyproject.toml
├── README.md
└── LICENSE
```

---

## 🔮 Roadmap

- [ ] AI image generation (DALL-E, Stable Diffusion) for scene visuals
- [ ] Stock footage integration (Pexels, Pixabay API)
- [ ] Auto-captions (Whisper)
- [ ] YouTube auto-upload
- [ ] Web UI
- [ ] Multi-scene smart pacing
- [ ] Sound effects library
- [ ] More style presets

---

## 🤝 Contributing

Pull requests welcome! Check the roadmap above for ideas, or open an issue.

---

**MIT License. Free forever. Built for creators.**
