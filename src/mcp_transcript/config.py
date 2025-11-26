"""Configuration management for MCP Transcript."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, Literal
import os

from dotenv import load_dotenv


@dataclass
class TranscriptionConfig:
    """Configuration for transcription settings."""

    # Engine selection: whisper (local) or google (cloud API)
    engine: Literal["whisper", "google"] = "whisper"

    # Whisper model settings (used when engine=whisper)
    model_size: str = "base"  # tiny, base, small, medium, large-v2, large-v3
    device: str = "auto"  # auto, cpu, cuda
    compute_type: str = "auto"  # auto, int8, float16, float32

    # Google API settings (used when engine=google)
    google_api_key: Optional[str] = None

    # Language settings
    language: Optional[str] = None  # None for auto-detection
    task: str = "transcribe"  # transcribe or translate

    # Output settings
    word_timestamps: bool = True
    vad_filter: bool = True  # Voice Activity Detection


@dataclass
class DiarizationConfig:
    """Configuration for speaker diarization settings."""

    enabled: bool = True
    min_speakers: Optional[int] = None
    max_speakers: Optional[int] = None
    huggingface_token: Optional[str] = None


@dataclass
class OutputConfig:
    """Configuration for output settings."""

    include_timestamps: bool = True
    timestamp_interval: int = 0  # 0 = per segment, >0 = every N seconds
    include_metadata: bool = True
    include_summary: bool = False
    speaker_labels: dict = field(default_factory=dict)  # {Speaker 1: "John", ...}


@dataclass
class Config:
    """Main configuration container."""

    transcription: TranscriptionConfig = field(default_factory=TranscriptionConfig)
    diarization: DiarizationConfig = field(default_factory=DiarizationConfig)
    output: OutputConfig = field(default_factory=OutputConfig)

    # Supported audio formats
    supported_formats: tuple = (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm")

    @classmethod
    def load(cls, config_path: Optional[Path] = None) -> "Config":
        """Load configuration from environment and optional config file."""
        load_dotenv()

        config = cls()

        # Load HuggingFace token from environment
        hf_token = os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACE_TOKEN")
        if hf_token:
            config.diarization.huggingface_token = hf_token

        # Load transcription engine from environment
        engine = os.getenv("MCP_TRANSCRIPT_ENGINE")
        if engine and engine.lower() in ("whisper", "google"):
            config.transcription.engine = engine.lower()

        # Load Google API key from environment
        google_api_key = os.getenv("GOOGLE_API_KEY")
        if google_api_key:
            config.transcription.google_api_key = google_api_key

        # Load model preferences from environment
        model_size = os.getenv("MCP_TRANSCRIPT_MODEL")
        if model_size:
            config.transcription.model_size = model_size

        device = os.getenv("MCP_TRANSCRIPT_DEVICE")
        if device:
            config.transcription.device = device

        return config


# Default configuration instance
default_config = Config()
