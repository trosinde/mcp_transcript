"""Speaker diarization using pyannote.audio."""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import os

from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn

from mcp_transcript.config import DiarizationConfig
from mcp_transcript.transcriber import TranscriptSegment, TranscriptResult


@dataclass
class SpeakerSegment:
    """A segment with speaker information."""

    start: float
    end: float
    speaker: str


@dataclass
class DiarizedSegment:
    """A transcript segment with speaker attribution."""

    start: float
    end: float
    text: str
    speaker: str
    words: list[dict]
    confidence: float = 0.0


@dataclass
class DiarizationResult:
    """Result of speaker diarization."""

    segments: list[DiarizedSegment]
    speakers: list[str]
    language: str
    duration: float


class Diarizer:
    """Performs speaker diarization on audio."""

    def __init__(self, config: Optional[DiarizationConfig] = None):
        self.config = config or DiarizationConfig()
        self._pipeline = None

    def _get_token(self) -> Optional[str]:
        """Get HuggingFace token from config or environment."""
        token = self.config.huggingface_token
        if not token:
            token = os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACE_TOKEN")
        return token

    def load_pipeline(self, progress: Optional[Progress] = None) -> None:
        """
        Load the diarization pipeline.

        Args:
            progress: Optional Rich progress bar

        Raises:
            RuntimeError: If HuggingFace token is missing
        """
        if self._pipeline is not None:
            return

        token = self._get_token()
        if not token:
            raise RuntimeError(
                "HuggingFace token required for speaker diarization.\n"
                "Set the HF_TOKEN environment variable or provide token in config.\n"
                "Get your token at: https://huggingface.co/settings/tokens\n"
                "You also need to accept the model terms at:\n"
                "  https://huggingface.co/pyannote/speaker-diarization-3.1\n"
                "  https://huggingface.co/pyannote/segmentation-3.0"
            )

        if progress:
            task = progress.add_task(
                "[cyan]Loading diarization model...",
                total=None
            )

        from pyannote.audio import Pipeline

        self._pipeline = Pipeline.from_pretrained(
            "pyannote/speaker-diarization-3.1",
            use_auth_token=token,
        )

        # Move to GPU if available
        try:
            import torch
            if torch.cuda.is_available():
                self._pipeline.to(torch.device("cuda"))
        except ImportError:
            pass

        if progress:
            progress.remove_task(task)

    def diarize(
        self,
        audio_path: Path,
        progress: Optional[Progress] = None,
    ) -> list[SpeakerSegment]:
        """
        Perform speaker diarization on audio file.

        Args:
            audio_path: Path to the audio file
            progress: Optional Rich progress bar

        Returns:
            List of SpeakerSegment with speaker labels
        """
        self.load_pipeline(progress)

        if progress:
            task = progress.add_task("[cyan]Identifying speakers...", total=None)

        # Run diarization
        diarization_params = {}
        if self.config.min_speakers is not None:
            diarization_params["min_speakers"] = self.config.min_speakers
        if self.config.max_speakers is not None:
            diarization_params["max_speakers"] = self.config.max_speakers

        diarization = self._pipeline(str(audio_path), **diarization_params)

        # Convert to SpeakerSegment list
        segments = []
        for turn, _, speaker in diarization.itertracks(yield_label=True):
            segments.append(
                SpeakerSegment(
                    start=turn.start,
                    end=turn.end,
                    speaker=speaker,
                )
            )

        if progress:
            progress.remove_task(task)

        return segments

    def align_transcript_with_speakers(
        self,
        transcript: TranscriptResult,
        speaker_segments: list[SpeakerSegment],
        speaker_labels: Optional[dict[str, str]] = None,
    ) -> DiarizationResult:
        """
        Align transcription segments with speaker information.

        Args:
            transcript: TranscriptResult from transcriber
            speaker_segments: Speaker segments from diarization
            speaker_labels: Optional mapping of speaker IDs to names

        Returns:
            DiarizationResult with speaker-attributed segments
        """
        speaker_labels = speaker_labels or {}
        diarized_segments = []
        all_speakers = set()

        for seg in transcript.segments:
            # Find the speaker who spoke most during this segment
            speaker = self._find_dominant_speaker(
                seg.start, seg.end, speaker_segments
            )
            all_speakers.add(speaker)

            # Apply custom label if provided
            display_speaker = speaker_labels.get(speaker, speaker)

            diarized_segments.append(
                DiarizedSegment(
                    start=seg.start,
                    end=seg.end,
                    text=seg.text,
                    speaker=display_speaker,
                    words=seg.words,
                    confidence=seg.confidence,
                )
            )

        # Get unique speakers in order of appearance
        speakers_ordered = []
        for seg in diarized_segments:
            if seg.speaker not in speakers_ordered:
                speakers_ordered.append(seg.speaker)

        return DiarizationResult(
            segments=diarized_segments,
            speakers=speakers_ordered,
            language=transcript.language,
            duration=transcript.duration,
        )

    def _find_dominant_speaker(
        self,
        start: float,
        end: float,
        speaker_segments: list[SpeakerSegment],
    ) -> str:
        """Find the speaker who spoke most during a time range."""
        speaker_durations: dict[str, float] = {}

        for seg in speaker_segments:
            # Calculate overlap
            overlap_start = max(start, seg.start)
            overlap_end = min(end, seg.end)
            overlap = max(0, overlap_end - overlap_start)

            if overlap > 0:
                speaker_durations[seg.speaker] = (
                    speaker_durations.get(seg.speaker, 0) + overlap
                )

        if not speaker_durations:
            return "UNKNOWN"

        # Return speaker with most overlap
        return max(speaker_durations, key=speaker_durations.get)

    def unload_pipeline(self) -> None:
        """Unload the pipeline to free memory."""
        self._pipeline = None

    def __enter__(self) -> "Diarizer":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.unload_pipeline()


def create_diarization_result_without_diarization(
    transcript: TranscriptResult,
) -> DiarizationResult:
    """
    Create a DiarizationResult from transcript without actual diarization.

    Used when diarization is disabled.
    """
    segments = [
        DiarizedSegment(
            start=seg.start,
            end=seg.end,
            text=seg.text,
            speaker="Speaker",
            words=seg.words,
            confidence=seg.confidence,
        )
        for seg in transcript.segments
    ]

    return DiarizationResult(
        segments=segments,
        speakers=["Speaker"],
        language=transcript.language,
        duration=transcript.duration,
    )
