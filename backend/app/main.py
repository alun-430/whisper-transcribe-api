import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.models.schemas import HealthResponse, TranscriptionResponse
from app.services.audio_extractor import (
    FFmpegError,
    check_ffmpeg_available,
    extract_audio,
    get_media_duration,
)
from app.services.transcriber import get_whisper_model, normalize_language, transcribe_audio


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.temp_dir.mkdir(parents=True, exist_ok=True)
    if not check_ffmpeg_available():
        print("[WARN] FFmpeg not found. Install FFmpeg before transcribing.")
    else:
        print("[INFO] FFmpeg is available.")
    print(f"[INFO] Loading Whisper model: {settings.whisper_model} ...")
    get_whisper_model()
    print("[INFO] Whisper model loaded.")
    yield


app = FastAPI(
    title=settings.app_name,
    description="Extract audio from video with FFmpeg and transcribe with OpenAI Whisper.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _validate_extension(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    allowed = settings.allowed_video_extensions | settings.allowed_audio_extensions
    if ext not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed: {sorted(allowed)}",
        )
    return ext


@app.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="ok",
        whisper_model=settings.whisper_model,
        ffmpeg_available=check_ffmpeg_available(),
    )


@app.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe(
    file: UploadFile = File(..., description="Video or audio file to transcribe"),
    language: str | None = Form(
        default=None,
        description="Language code: zh, en, ja, etc. Leave empty for auto-detect.",
        examples=["zh"],
    ),
):
    if not check_ffmpeg_available():
        raise HTTPException(
            status_code=503,
            detail="FFmpeg is not installed or not in PATH.",
        )

    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required.")

    ext = _validate_extension(file.filename)

    content = await file.read()
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Max size: {settings.max_upload_mb} MB",
        )
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    job_id = uuid.uuid4().hex
    job_dir = settings.temp_dir / job_id
    job_dir.mkdir(parents=True, exist_ok=True)

    input_path = job_dir / f"input{ext}"
    audio_path = job_dir / "audio.wav"

    try:
        input_path.write_bytes(content)

        extract_audio(input_path, audio_path)

        result = transcribe_audio(audio_path, language=normalize_language(language))

        duration = get_media_duration(input_path)
        if duration is not None:
            result.duration = duration

        return result

    except FFmpegError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Transcription failed: {exc}",
        ) from exc
    finally:
        _cleanup_dir(job_dir)


def _cleanup_dir(path: Path) -> None:
    if not path.exists():
        return
    for item in path.iterdir():
        if item.is_file():
            item.unlink(missing_ok=True)
    path.rmdir()


@app.post("/transcribe/url", response_model=TranscriptionResponse)
async def transcribe_from_url(
    url: str = Form(..., description="Direct URL to video/audio file"),
    language: str | None = Form(
        default=None,
        description="Language code: zh, en, ja, etc. Leave empty for auto-detect.",
        examples=["zh"],
    ),
):
    """Download media from URL, extract audio, and transcribe."""
    import httpx

    if not check_ffmpeg_available():
        raise HTTPException(status_code=503, detail="FFmpeg is not installed.")

    job_id = uuid.uuid4().hex
    job_dir = settings.temp_dir / job_id
    job_dir.mkdir(parents=True, exist_ok=True)

    input_path = job_dir / "input_media"
    audio_path = job_dir / "audio.wav"

    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=120) as client:
            response = await client.get(url)
            response.raise_for_status()

            if len(response.content) > settings.max_upload_bytes:
                raise HTTPException(
                    status_code=413,
                    detail=f"Remote file too large. Max: {settings.max_upload_mb} MB",
                )

            content_type = response.headers.get("content-type", "")
            ext = _guess_extension(url, content_type)
            input_path = job_dir / f"input{ext}"
            input_path.write_bytes(response.content)

        extract_audio(input_path, audio_path)

        result = transcribe_audio(audio_path, language=normalize_language(language))

        duration = get_media_duration(input_path)
        if duration is not None:
            result.duration = duration

        return result

    except httpx.HTTPError as exc:
        raise HTTPException(status_code=422, detail=f"Failed to download URL: {exc}") from exc
    except FFmpegError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Transcription failed: {exc}") from exc
    finally:
        _cleanup_dir(job_dir)


def _guess_extension(url: str, content_type: str) -> str:
    from urllib.parse import urlparse

    path_ext = Path(urlparse(url).path).suffix.lower()
    if path_ext in settings.allowed_video_extensions | settings.allowed_audio_extensions:
        return path_ext

    type_map = {
        "video/mp4": ".mp4",
        "video/webm": ".webm",
        "audio/mpeg": ".mp3",
        "audio/wav": ".wav",
        "audio/x-wav": ".wav",
        "audio/mp4": ".m4a",
    }
    for mime, ext in type_map.items():
        if mime in content_type:
            return ext

    return ".mp4"
