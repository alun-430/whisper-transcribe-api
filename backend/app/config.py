from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Whisper Transcription Service"
    debug: bool = False

    # Whisper
    whisper_model: str = "base"
    whisper_language: str | None = None  # None = auto-detect
    whisper_device: str = "cpu"  # cpu | cuda

    # FFmpeg
    ffmpeg_path: str = "ffmpeg"
    audio_sample_rate: int = 16000
    audio_channels: int = 1

    # Upload limits
    max_upload_mb: int = 500
    allowed_video_extensions: set[str] = {
        ".mp4", ".avi", ".mov", ".mkv", ".webm", ".flv", ".wmv", ".m4v"
    }
    allowed_audio_extensions: set[str] = {
        ".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac", ".wma"
    }

    # Temp files
    temp_dir: Path = Path("temp")

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024


settings = Settings()
