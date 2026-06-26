from pydantic import BaseModel, Field


class TranscriptSegment(BaseModel):
    id: int
    start: float = Field(description="Segment start time in seconds")
    end: float = Field(description="Segment end time in seconds")
    text: str


class TranscriptionResponse(BaseModel):
    text: str = Field(description="Full transcription text")
    language: str | None = Field(default=None, description="Detected or specified language")
    duration: float | None = Field(default=None, description="Audio duration in seconds")
    segments: list[TranscriptSegment] = Field(default_factory=list)


class HealthResponse(BaseModel):
    status: str
    whisper_model: str
    ffmpeg_available: bool
