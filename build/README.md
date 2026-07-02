# 🎬 EchoScribe AI — Free AI Meeting & Video Assistant

Built from scratch in Python — a **free, self-hosted alternative** to paid tools like Otter.ai or Fireflies (₹2000+/month). EchoScribe AI does everything they do, and adds a chat-with-your-meeting feature on top.

> This is an AI-powered assistant that **analyzes recordings of meetings and videos** after the fact — it does not join or run a live meeting.

## ✅ What it does

- 🎥 Takes any **YouTube URL**, uploaded file, or local **audio/video file** as input
- 🗣️ Transcribes **English** meetings using local **Whisper AI**
- 🗣️ Transcribes **Hindi & Hinglish** meetings using **Sarvam AI**
- 📋 Summarises the full meeting in clean bullet points
- ✅ Extracts **action items** with owner + deadline
- 🔑 Extracts **key decisions** made in the meeting
- ❓ Extracts **open questions** and follow-ups
- 💬 Lets you **chat with your meeting** using RAG (LangChain + ChromaDB)
- ⬇️ Exports the full report as **PDF** or **TXT**
- 📱 Fully responsive UI — works on desktop, tablet, and mobile

## 🧱 Tech Stack

| Layer | Technology |
|---|---|
| UI | Streamlit, custom responsive CSS |
| LLM orchestration | LangChain (LCEL) |
| LLM | Mistral AI (`mistral-small-latest`) |
| Speech-to-Text | OpenAI Whisper (local) + Sarvam AI STT-Translate |
| Audio ingestion | yt-dlp, pydub, FFmpeg |
| Vector search / RAG | ChromaDB + HuggingFace `all-MiniLM-L6-v2` embeddings |
| Export | ReportLab (PDF) |
| Infra | Docker, python-dotenv |

## 🚀 Setup

### 1. Prerequisites
- Python 3.10+
- [FFmpeg](https://ffmpeg.org/download.html) installed and on your PATH
- A free [Mistral AI](https://console.mistral.ai/) API key (required)
- A [Sarvam AI](https://www.sarvam.ai/) API key (optional — only for Hinglish mode)

### 2. Install
```bash
git clone <your-repo-url>
cd echoscribe-ai
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure
```bash
cp .env.example .env
# then edit .env and add your MISTRAL_API_KEY (and SARVAM_API_KEY if needed)
```

### 4. Run
```bash
# Web app
streamlit run app.py

# or CLI
python main.py
```

### 5. Run with Docker (optional)
```bash
docker build -t echoscribe-ai .
docker run -p 8501:8501 --env-file .env echoscribe-ai
```
Then open http://localhost:8501

## 🔐 Security notes
- API keys are read from a local `.env` file only — never hardcoded, never committed (`.env` is gitignored).
- Each analysis session uses an isolated, in-memory vector store — one video's transcript never leaks into another session's answers, and nothing is persisted to disk by default.
- Uploaded/downloaded media is deleted automatically after each pipeline run.

## 📁 Project structure
```
.
├── app.py                  # Streamlit web app
├── main.py                 # CLI entry point
├── test.py                 # Manual smoke test
├── core/
│   ├── transcriber.py       # Whisper / Sarvam STT
│   ├── summarizer.py        # Title + summary generation
│   ├── extractor.py         # Action items / decisions / questions
│   ├── rag_engine.py        # RAG chat chain
│   └── vector_store.py      # ChromaDB (session-isolated)
├── utils/
│   ├── audio_processor.py   # Download / convert / chunk audio
│   └── pdf_export.py        # PDF report generation
├── requirements.txt
├── .env.example
├── Dockerfile
└── .streamlit/config.toml
```

## 📌 Roadmap ideas
- Multi-language support beyond English/Hinglish
- Speaker diarization
- Slack/email export of the report
- Batch processing of multiple videos

---
Built as a personal project to explore end-to-end LLM application design: audio pipelines, RAG, and production-grade Streamlit UI.
