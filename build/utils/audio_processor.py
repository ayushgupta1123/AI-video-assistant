import os
import shutil
import tempfile
import yt_dlp
from pydub import AudioSegment

DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


def _check_ffmpeg():
    if shutil.which("ffmpeg") is None:
        raise RuntimeError(
            "FFmpeg was not found on this system. Install it "
            "(e.g. 'apt install ffmpeg' / 'brew install ffmpeg') and try again."
        )


def download_youtube_audio(url: str) -> str:
    _check_ffmpeg()
    output_path = os.path.join(DOWNLOAD_DIR, "%(title).100s_%(id)s.%(ext)s")
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_path,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
                "preferredquality": "192",
            }
        ],
        "quiet": True,
        "noplaylist": True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            filename = os.path.splitext(filename)[0] + ".wav"
    except Exception as exc:
        raise RuntimeError(f"Failed to download audio from YouTube URL: {exc}")

    if not os.path.exists(filename):
        raise RuntimeError("YouTube audio download completed but the WAV file was not found.")

    return filename


def convert_to_wav(input_path: str) -> str:
    """Convert any audio/video file to WAV format using pydub."""
    _check_ffmpeg()
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"File not found: {input_path}")

    output_path = os.path.splitext(input_path)[0] + "_converted.wav"
    try:
        audio = AudioSegment.from_file(input_path)
    except Exception as exc:
        raise RuntimeError(f"Could not read/convert '{input_path}': {exc}")

    audio = audio.set_channels(1).set_frame_rate(16000)  # 16kHz mono for STT
    audio.export(output_path, format="wav")
    return output_path


def save_uploaded_file(uploaded_file) -> str:
    """
    Persist a Streamlit UploadedFile (or any file-like object with .name and
    .getbuffer()) to a temp path so it can be processed like a local file.
    """
    suffix = os.path.splitext(uploaded_file.name)[1] or ".bin"
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix, dir=DOWNLOAD_DIR)
    try:
        tmp.write(uploaded_file.getbuffer())
    finally:
        tmp.close()
    return tmp.name


def chunk_audio(wav_path: str, chunk_minutes: int = 10) -> list:
    audio = AudioSegment.from_wav(wav_path)
    chunk_ms = chunk_minutes * 60 * 1000

    if len(audio) == 0:
        raise RuntimeError("The audio file appears to be empty (0 seconds).")

    chunks = []
    for i, start in enumerate(range(0, len(audio), chunk_ms)):
        chunk = audio[start:start + chunk_ms]
        chunk_path = f"{wav_path}_chunk_{i}.wav"
        chunk.export(chunk_path, format="wav")
        chunks.append(chunk_path)

    return chunks


def process_input(source) -> list:
    """
    Accepts:
      - a YouTube URL (str starting with http/https)
      - a local file path (str)
      - an uploaded file object (Streamlit UploadedFile)
    Returns a list of chunked WAV file paths ready for transcription.
    """
    if hasattr(source, "getbuffer") and hasattr(source, "name"):
        print("Detected uploaded file. Saving and converting to WAV...")
        local_path = save_uploaded_file(source)
        wav_path = convert_to_wav(local_path)
    elif isinstance(source, str) and (source.startswith("http://") or source.startswith("https://")):
        print("Detected YouTube URL. Downloading audio...")
        wav_path = download_youtube_audio(source)
    elif isinstance(source, str) and source.strip():
        print("Detected local file path. Converting to WAV...")
        wav_path = convert_to_wav(source.strip())
    else:
        raise ValueError("No valid source provided (URL, file path, or uploaded file).")

    print("Chunking audio...")
    chunks = chunk_audio(wav_path)
    print(f"Audio ready — {len(chunks)} chunk(s) created.")
    return chunks


def cleanup_files(paths: list) -> None:
    """Best-effort cleanup of temp/intermediate audio files after a run."""
    for path in paths:
        try:
            if path and os.path.exists(path):
                os.remove(path)
        except OSError:
            pass
