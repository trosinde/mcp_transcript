"""Audio file handling and processing for MCP Transcript."""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import tempfile
import os

from pydub import AudioSegment
from pydub.exceptions import CouldntDecodeError

from mcp_transcript.utils import validate_audio_file, format_duration


@dataclass
class AudioInfo:
    """Information about an audio file."""

    path: Path
    duration_seconds: float
    channels: int
    sample_rate: int
    format: str

    @property
    def duration_formatted(self) -> str:
        """Get formatted duration string."""
        return format_duration(self.duration_seconds)


class AudioProcessor:
    """Handles audio file loading and preprocessing."""

    def __init__(self, supported_formats: tuple[str, ...]):
        self.supported_formats = supported_formats
        self._temp_files: list[str] = []

    def load(self, file_path: Path) -> AudioSegment:
        """
        Load an audio file.

        Args:
            file_path: Path to the audio file

        Returns:
            AudioSegment object

        Raises:
            ValueError: If file is invalid or unsupported
            RuntimeError: If loading fails
        """
        is_valid, error = validate_audio_file(file_path, self.supported_formats)
        if not is_valid:
            raise ValueError(error)

        try:
            # Determine format from extension
            format_name = file_path.suffix.lower().lstrip(".")
            if format_name == "m4a":
                format_name = "m4a"  # pydub handles this

            audio = AudioSegment.from_file(str(file_path), format=format_name)
            return audio

        except CouldntDecodeError as e:
            raise RuntimeError(
                f"Failed to decode audio file. Ensure FFmpeg is installed. Error: {e}"
            )
        except Exception as e:
            raise RuntimeError(f"Failed to load audio file: {e}")

    def get_info(self, file_path: Path) -> AudioInfo:
        """
        Get information about an audio file.

        Args:
            file_path: Path to the audio file

        Returns:
            AudioInfo object with file details
        """
        audio = self.load(file_path)

        return AudioInfo(
            path=file_path,
            duration_seconds=len(audio) / 1000.0,  # pydub uses milliseconds
            channels=audio.channels,
            sample_rate=audio.frame_rate,
            format=file_path.suffix.lower().lstrip("."),
        )

    def convert_to_wav(
        self,
        file_path: Path,
        sample_rate: int = 16000,
        channels: int = 1,
    ) -> Path:
        """
        Convert audio file to WAV format suitable for transcription.

        Args:
            file_path: Path to the source audio file
            sample_rate: Target sample rate (default 16kHz for Whisper)
            channels: Number of channels (default 1 for mono)

        Returns:
            Path to the converted WAV file (temporary file)
        """
        audio = self.load(file_path)

        # Convert to mono if needed
        if audio.channels != channels:
            audio = audio.set_channels(channels)

        # Resample if needed
        if audio.frame_rate != sample_rate:
            audio = audio.set_frame_rate(sample_rate)

        # Export to temporary WAV file
        temp_fd, temp_path = tempfile.mkstemp(suffix=".wav")
        os.close(temp_fd)
        self._temp_files.append(temp_path)

        audio.export(temp_path, format="wav")

        return Path(temp_path)

    def cleanup(self) -> None:
        """Remove any temporary files created during processing."""
        for temp_path in self._temp_files:
            try:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
            except OSError:
                pass
        self._temp_files.clear()

    def __enter__(self) -> "AudioProcessor":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.cleanup()
