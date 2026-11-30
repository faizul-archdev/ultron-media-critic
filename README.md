# 🎬 ULTRON Media Critic (`analyze_video.py`)

A lightweight, **100% local (`$0.00`)** video & audio inspection pipeline built in Python using **FFmpeg**, **FFprobe**, and **Ollama (`Qwen2.5-VL`)**.

## ✨ What It Does
- **Smart Keyframe Timeline:** Probes any local video (`.mp4`, `.mov`, `.mkv`) and extracts evenly spaced frames across the full duration.
- **Offline Vision Summarization:** Uses `Qwen2.5-VL` via local Ollama API to describe each visual moment without uploading videos to the cloud.
- **Audio Mastering Audit:** Uses `FFmpeg volumedetect` to measure mean loudness (`dB`), peak clipping risk, and dynamic punch range.

## 🚀 Quick Usage
```bash
python3 analyze_video.py path/to/your/video.mov
```

## 🛠️ Requirements
- Python 3.9+
- `ffmpeg` & `ffprobe` installed in PATH
- Local [Ollama](https://ollama.com) running with `qwen2.5vl:3b` (`ollama pull qwen2.5vl:3b`)

---
*Built by **Faizul (ArchDev)** • Private & Local-First Engineering*
