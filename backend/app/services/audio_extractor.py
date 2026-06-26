import shutil
import subprocess
from pathlib import Path

from app.config import settings


class FFmpegError(Exception):
    pass


def check_ffmpeg_available() -> bool:
    return shutil.which(settings.ffmpeg_path) is not None


def extract_audio(input_path: Path, output_path: Path) -> Path:
    """Extract mono 16kHz WAV audio from video/audio file using FFmpeg."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        settings.ffmpeg_path,
        "-y",
        "-i",
        str(input_path),
        "-vn",
        "-acodec",
        "pcm_s16le",
        "-ar",
        str(settings.audio_sample_rate),
        "-ac",
        str(settings.audio_channels),
        str(output_path),
    ]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError as exc:
        raise FFmpegError(
            f"FFmpeg not found at '{settings.ffmpeg_path}'. "
            "Install FFmpeg and add it to PATH."
        ) from exc

    if result.returncode != 0:
        stderr = result.stderr.strip() or "Unknown FFmpeg error"
        raise FFmpegError(f"Audio extraction failed: {stderr}")

    if not output_path.exists() or output_path.stat().st_size == 0:
        raise FFmpegError("FFmpeg produced an empty audio file")

    return output_path


def get_media_duration(input_path: Path) -> float | None:
    """Get media duration in seconds via ffprobe."""
    ffprobe = settings.ffmpeg_path.replace("ffmpeg", "ffprobe")
    if not shutil.which(ffprobe):
        ffprobe = "ffprobe"
    if not shutil.which(ffprobe):
        return None

    cmd = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(input_path),
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return float(result.stdout.strip())
    except (subprocess.CalledProcessError, ValueError):
        return None
