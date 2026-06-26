from pathlib import Path

import whisper

from app.config import settings
from app.models.schemas import TranscriptSegment, TranscriptionResponse

_model_cache: whisper.Whisper | None = None

# Swagger UI 常把可选字段默认填成 "string"，需当作未指定
_PLACEHOLDER_LANGUAGES = frozenset({"string", "null", "none", "auto", "undefined", ""})


def normalize_language(language: str | None) -> str | None:
    if language is None:
        return None
    lang = language.strip().lower()
    if lang in _PLACEHOLDER_LANGUAGES:
        return None
    return lang


def get_whisper_model() -> whisper.Whisper:
    global _model_cache
    if _model_cache is None:
        _model_cache = whisper.load_model(
            settings.whisper_model,
            device=settings.whisper_device,
        )
    return _model_cache


def transcribe_audio(
    audio_path: Path,
    language: str | None = None,
) -> TranscriptionResponse:
    model = get_whisper_model()

    options: dict = {"verbose": False}
    lang = normalize_language(language) or normalize_language(settings.whisper_language)
    if lang:
        supported = set(whisper.tokenizer.LANGUAGES.keys())
        if lang not in supported:
            raise ValueError(
                f"Unsupported language: '{lang}'. "
                f"Use ISO codes like zh, en, ja, or leave empty for auto-detect."
            )
        options["language"] = lang

    result = model.transcribe(str(audio_path), **options)

    segments = [
        TranscriptSegment(
            id=seg["id"],
            start=seg["start"],
            end=seg["end"],
            text=seg["text"].strip(),
        )
        for seg in result.get("segments", [])
    ]

    return TranscriptionResponse(
        text=result.get("text", "").strip(),
        language=result.get("language"),
        duration=segments[-1].end if segments else None,
        segments=segments,
    )
