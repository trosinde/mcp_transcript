"""Pytest fixtures for MCP Transcript tests."""

import tempfile
from pathlib import Path
from typing import Generator

import pytest

from mcp_transcript.config import (
    Config,
    TranscriptionConfig,
    DiarizationConfig,
    OutputConfig,
)
from mcp_transcript.transcriber import TranscriptResult, TranscriptSegment
from mcp_transcript.diarizer import DiarizationResult, DiarizedSegment


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for tests."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_audio_path(temp_dir: Path) -> Path:
    """Create a mock audio file path for testing."""
    audio_file = temp_dir / "test_audio.wav"
    # Create an empty file to simulate an audio file
    audio_file.touch()
    return audio_file


@pytest.fixture
def config() -> Config:
    """Create a default Config object for testing."""
    return Config()


@pytest.fixture
def transcription_config() -> TranscriptionConfig:
    """Create a default TranscriptionConfig for testing."""
    return TranscriptionConfig(
        model_size="base",
        device="cpu",
        compute_type="int8",
        language=None,
        task="transcribe",
        word_timestamps=True,
        vad_filter=True,
    )


@pytest.fixture
def diarization_config() -> DiarizationConfig:
    """Create a default DiarizationConfig for testing."""
    return DiarizationConfig(
        enabled=True,
        min_speakers=None,
        max_speakers=None,
        huggingface_token=None,
    )


@pytest.fixture
def output_config() -> OutputConfig:
    """Create a default OutputConfig for testing."""
    return OutputConfig(
        include_timestamps=True,
        timestamp_interval=0,
        include_metadata=True,
        include_summary=False,
        speaker_labels={},
    )


@pytest.fixture
def mock_transcript_result() -> TranscriptResult:
    """Create a mock TranscriptResult with sample segments."""
    segments = [
        TranscriptSegment(
            start=0.0,
            end=3.5,
            text="Hello, this is the first segment.",
            words=[
                {"word": "Hello", "start": 0.0, "end": 0.5, "probability": 0.98},
                {"word": ",", "start": 0.5, "end": 0.6, "probability": 0.95},
                {"word": "this", "start": 0.6, "end": 0.9, "probability": 0.97},
                {"word": "is", "start": 0.9, "end": 1.1, "probability": 0.99},
                {"word": "the", "start": 1.1, "end": 1.3, "probability": 0.98},
                {"word": "first", "start": 1.3, "end": 1.8, "probability": 0.96},
                {"word": "segment", "start": 1.8, "end": 3.5, "probability": 0.94},
                {"word": ".", "start": 3.5, "end": 3.5, "probability": 0.92},
            ],
            confidence=0.96,
        ),
        TranscriptSegment(
            start=3.5,
            end=7.2,
            text="This is the second segment with more text.",
            words=[
                {"word": "This", "start": 3.5, "end": 3.8, "probability": 0.97},
                {"word": "is", "start": 3.8, "end": 4.0, "probability": 0.98},
                {"word": "the", "start": 4.0, "end": 4.2, "probability": 0.99},
                {"word": "second", "start": 4.2, "end": 4.8, "probability": 0.96},
                {"word": "segment", "start": 4.8, "end": 5.3, "probability": 0.95},
                {"word": "with", "start": 5.3, "end": 5.6, "probability": 0.97},
                {"word": "more", "start": 5.6, "end": 5.9, "probability": 0.98},
                {"word": "text", "start": 5.9, "end": 7.2, "probability": 0.93},
                {"word": ".", "start": 7.2, "end": 7.2, "probability": 0.91},
            ],
            confidence=0.95,
        ),
        TranscriptSegment(
            start=7.2,
            end=10.0,
            text="And this is the final segment.",
            words=[
                {"word": "And", "start": 7.2, "end": 7.5, "probability": 0.98},
                {"word": "this", "start": 7.5, "end": 7.8, "probability": 0.97},
                {"word": "is", "start": 7.8, "end": 8.0, "probability": 0.99},
                {"word": "the", "start": 8.0, "end": 8.2, "probability": 0.98},
                {"word": "final", "start": 8.2, "end": 8.8, "probability": 0.96},
                {"word": "segment", "start": 8.8, "end": 10.0, "probability": 0.94},
                {"word": ".", "start": 10.0, "end": 10.0, "probability": 0.92},
            ],
            confidence=0.96,
        ),
    ]

    return TranscriptResult(
        segments=segments,
        language="en",
        language_probability=0.97,
        duration=10.0,
    )


@pytest.fixture
def mock_diarization_result() -> DiarizationResult:
    """Create a mock DiarizationResult with sample segments."""
    segments = [
        DiarizedSegment(
            start=0.0,
            end=3.5,
            text="Hello, this is the first segment.",
            speaker="SPEAKER_00",
            words=[
                {"word": "Hello", "start": 0.0, "end": 0.5, "probability": 0.98},
                {"word": ",", "start": 0.5, "end": 0.6, "probability": 0.95},
                {"word": "this", "start": 0.6, "end": 0.9, "probability": 0.97},
                {"word": "is", "start": 0.9, "end": 1.1, "probability": 0.99},
                {"word": "the", "start": 1.1, "end": 1.3, "probability": 0.98},
                {"word": "first", "start": 1.3, "end": 1.8, "probability": 0.96},
                {"word": "segment", "start": 1.8, "end": 3.5, "probability": 0.94},
                {"word": ".", "start": 3.5, "end": 3.5, "probability": 0.92},
            ],
            confidence=0.96,
        ),
        DiarizedSegment(
            start=3.5,
            end=7.2,
            text="This is the second segment with more text.",
            speaker="SPEAKER_01",
            words=[
                {"word": "This", "start": 3.5, "end": 3.8, "probability": 0.97},
                {"word": "is", "start": 3.8, "end": 4.0, "probability": 0.98},
                {"word": "the", "start": 4.0, "end": 4.2, "probability": 0.99},
                {"word": "second", "start": 4.2, "end": 4.8, "probability": 0.96},
                {"word": "segment", "start": 4.8, "end": 5.3, "probability": 0.95},
                {"word": "with", "start": 5.3, "end": 5.6, "probability": 0.97},
                {"word": "more", "start": 5.6, "end": 5.9, "probability": 0.98},
                {"word": "text", "start": 5.9, "end": 7.2, "probability": 0.93},
                {"word": ".", "start": 7.2, "end": 7.2, "probability": 0.91},
            ],
            confidence=0.95,
        ),
        DiarizedSegment(
            start=7.2,
            end=10.0,
            text="And this is the final segment.",
            speaker="SPEAKER_00",
            words=[
                {"word": "And", "start": 7.2, "end": 7.5, "probability": 0.98},
                {"word": "this", "start": 7.5, "end": 7.8, "probability": 0.97},
                {"word": "is", "start": 7.8, "end": 8.0, "probability": 0.99},
                {"word": "the", "start": 8.0, "end": 8.2, "probability": 0.98},
                {"word": "final", "start": 8.2, "end": 8.8, "probability": 0.96},
                {"word": "segment", "start": 8.8, "end": 10.0, "probability": 0.94},
                {"word": ".", "start": 10.0, "end": 10.0, "probability": 0.92},
            ],
            confidence=0.96,
        ),
    ]

    return DiarizationResult(
        segments=segments,
        speakers=["SPEAKER_00", "SPEAKER_01"],
        language="en",
        duration=10.0,
    )
