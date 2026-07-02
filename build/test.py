"""
Manual smoke test — runs the full pipeline against a sample YouTube URL.
Requires MISTRAL_API_KEY (and SARVAM_API_KEY if testing hinglish) in .env.

Usage:
    python test.py
"""

from dotenv import load_dotenv
load_dotenv()  # MUST be before any core/ imports

from utils.audio_processor import process_input, cleanup_files
from core.transcriber import transcribe_all
from core.summarizer import summarize, generate_title
from core.extractor import extract_action_items, extract_key_decisions, extract_questions

SOURCE = "https://www.youtube.com/watch?v=_Q-e_nczWqM&t=223s"
LANGUAGE = "english"  # "english" -> Whisper, "hinglish" -> Sarvam

temp_files = []
try:
    chunks = process_input(SOURCE)
    temp_files.extend(chunks)

    transcript = transcribe_all(chunks, language=LANGUAGE)
    print("\n" + "=" * 60)
    print("📝 TRANSCRIPT")
    print("=" * 60)
    print(transcript[:500] + "..." if len(transcript) > 500 else transcript)

    title = generate_title(transcript)
    summary = summarize(transcript)

    print("\n" + "=" * 60)
    print(f"📌 TITLE: {title}")
    print("=" * 60)
    print("\n📋 SUMMARY")
    print("-" * 60)
    print(summary)

    action_items = extract_action_items(transcript)
    decisions = extract_key_decisions(transcript)
    questions = extract_questions(transcript)

    print("\n" + "=" * 60)
    print("✅ ACTION ITEMS")
    print("=" * 60)
    print(action_items)

    print("\n" + "=" * 60)
    print("🔑 KEY DECISIONS")
    print("=" * 60)
    print(decisions)

    print("\n" + "=" * 60)
    print("❓ OPEN QUESTIONS")
    print("=" * 60)
    print(questions)
finally:
    cleanup_files(temp_files)
