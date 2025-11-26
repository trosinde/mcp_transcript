"""Speech-to-text transcription using faster-whisper."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, Optional

from faster_whisper import WhisperModel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn

from mcp_transcript.config import TranscriptionConfig


@dataclass
class TranscriptSegment:
    """A segment of transcribed text."""

    start: float  # Start time in seconds
    end: float  # End time in seconds
    text: str
    words: list[dict] = field(default_factory=list)  # Word-level timestamps
    confidence: float = 0.0

    @property
    def duration(self) -> float:
        """Duration of the segment in seconds."""
        return self.end - self.start


@dataclass
class TranscriptResult:
    """Result of transcription."""

    segments: list[TranscriptSegment]
    language: str
    language_probability: float
    duration: float  # Total audio duration

    @property
    def full_text(self) -> str:
        """Get the full transcript as a single string."""
        return " ".join(seg.text.strip() for seg in self.segments)


class Transcriber:
    """Transcribes audio using faster-whisper (Whisper model)."""

    def __init__(self, config: Optional[TranscriptionConfig] = None):
        self.config = config or TranscriptionConfig()
        self._model: Optional[WhisperModel] = None

    def _get_device_and_compute(self) -> tuple[str, str]:
        """Determine the best device and compute type."""
        device = self.config.device
        compute_type = self.config.compute_type

        if device == "auto":
            try:
                import torch
                device = "cuda" if torch.cuda.is_available() else "cpu"
            except ImportError:
                device = "cpu"

        if compute_type == "auto":
            if device == "cuda":
                compute_type = "float16"
            else:
                compute_type = "int8"

        return device, compute_type

    def load_model(self, progress: Optional[Progress] = None) -> None:
        """
        Load the Whisper model.

        Args:
            progress: Optional Rich progress bar for download indication
        """
        if self._model is not None:
            return

        device, compute_type = self._get_device_and_compute()

        if progress:
            task = progress.add_task(
                f"[cyan]Loading Whisper model ({self.config.model_size})...",
                total=None
            )

        self._model = WhisperModel(
            self.config.model_size,
            device=device,
            compute_type=compute_type,
        )

        if progress:
            progress.remove_task(task)

    def transcribe(
        self,
        audio_path: Path,
        progress: Optional[Progress] = None,
    ) -> TranscriptResult:
        """
        Transcribe an audio file.

        Args:
            audio_path: Path to the audio file (should be WAV for best results)
            progress: Optional Rich progress bar

        Returns:
            TranscriptResult with segments and metadata
        """
        self.load_model(progress)

        if progress:
            task = progress.add_task("[cyan]Transcribing audio...", total=None)

        segments_iter, info = self._model.transcribe(
            str(audio_path),
            language=self.config.language,
            task=self.config.task,
            word_timestamps=self.config.word_timestamps,
            vad_filter=self.config.vad_filter,
        )

        # Collect segments
        segments = []
        for segment in segments_iter:
            words = []
            if segment.words:
                words = [
                    {
                        "word": w.word,
                        "start": w.start,
                        "end": w.end,
                        "probability": w.probability,
                    }
                    for w in segment.words
                ]

            segments.append(
                TranscriptSegment(
                    start=segment.start,
                    end=segment.end,
                    text=segment.text,
                    words=words,
                    confidence=segment.avg_logprob,
                )
            )

        if progress:
            progress.remove_task(task)

        return TranscriptResult(
            segments=segments,
            language=info.language,
            language_probability=info.language_probability,
            duration=info.duration,
        )

    def transcribe_with_progress(
        self,
        audio_path: Path,
    ) -> TranscriptResult:
        """
        Transcribe with automatic progress display.

        Args:
            audio_path: Path to the audio file

        Returns:
            TranscriptResult with segments and metadata
        """
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TimeElapsedColumn(),
        ) as progress:
            return self.transcribe(audio_path, progress)

    def unload_model(self) -> None:
        """Unload the model to free memory."""
        self._model = None

    def __enter__(self) -> "Transcriber":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.unload_model()
