"""Speech-to-text transcription using Google Cloud Speech-to-Text API."""

import base64
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
import urllib.request
import urllib.error

from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn

from mcp_transcript.config import TranscriptionConfig
from mcp_transcript.transcriber import TranscriptSegment, TranscriptResult


class GoogleTranscriptionError(Exception):
    """Error during Google Speech-to-Text transcription."""
    pass


class GoogleTranscriber:
    """Transcribes audio using Google Cloud Speech-to-Text API."""

    API_URL = "https://speech.googleapis.com/v1/speech:recognize"

    def __init__(self, config: Optional[TranscriptionConfig] = None):
        self.config = config or TranscriptionConfig()
        if not self.config.google_api_key:
            raise GoogleTranscriptionError(
                "Google API key is required. Set GOOGLE_API_KEY in .env file "
                "or pass --google-api-key option."
            )

    def _get_language_code(self) -> str:
        """Convert language setting to Google's language code format."""
        lang = self.config.language
        if not lang:
            return "en-US"  # Default to English

        # Map common codes to Google format
        language_map = {
            "en": "en-US",
            "es": "es-ES",
            "fr": "fr-FR",
            "de": "de-DE",
            "it": "it-IT",
            "pt": "pt-BR",
            "ru": "ru-RU",
            "ja": "ja-JP",
            "ko": "ko-KR",
            "zh": "zh-CN",
            "ar": "ar-SA",
            "hi": "hi-IN",
            "nl": "nl-NL",
            "pl": "pl-PL",
            "sv": "sv-SE",
            "da": "da-DK",
            "no": "nb-NO",
            "fi": "fi-FI",
        }

        return language_map.get(lang, f"{lang}-{lang.upper()}")

    def _read_audio_file(self, audio_path: Path) -> str:
        """Read audio file and encode as base64."""
        with open(audio_path, "rb") as f:
            audio_content = f.read()
        return base64.b64encode(audio_content).decode("utf-8")

    def _get_encoding(self, audio_path: Path) -> str:
        """Determine audio encoding from file extension."""
        suffix = audio_path.suffix.lower()
        encoding_map = {
            ".wav": "LINEAR16",
            ".flac": "FLAC",
            ".mp3": "MP3",
            ".ogg": "OGG_OPUS",
            ".webm": "WEBM_OPUS",
        }
        return encoding_map.get(suffix, "LINEAR16")

    def transcribe(
        self,
        audio_path: Path,
        progress: Optional[Progress] = None,
    ) -> TranscriptResult:
        """
        Transcribe an audio file using Google Speech-to-Text API.

        Args:
            audio_path: Path to the audio file
            progress: Optional Rich progress bar

        Returns:
            TranscriptResult with segments and metadata
        """
        if progress:
            task = progress.add_task("[cyan]Uploading to Google Speech-to-Text...", total=None)

        # Prepare request
        audio_content = self._read_audio_file(audio_path)
        encoding = self._get_encoding(audio_path)
        language_code = self._get_language_code()

        request_body = {
            "config": {
                "encoding": encoding,
                "languageCode": language_code,
                "enableAutomaticPunctuation": True,
                "enableWordTimeOffsets": self.config.word_timestamps,
                "model": "latest_long",  # Best for longer audio
            },
            "audio": {
                "content": audio_content
            }
        }

        # Make API request
        url = f"{self.API_URL}?key={self.config.google_api_key}"
        headers = {"Content-Type": "application/json"}
        data = json.dumps(request_body).encode("utf-8")

        if progress:
            progress.update(task, description="[cyan]Transcribing with Google API...")

        try:
            req = urllib.request.Request(url, data=data, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=300) as response:
                result = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8") if e.fp else str(e)
            raise GoogleTranscriptionError(f"Google API error ({e.code}): {error_body}")
        except urllib.error.URLError as e:
            raise GoogleTranscriptionError(f"Network error: {e.reason}")

        if progress:
            progress.remove_task(task)

        # Parse response
        segments = []
        total_duration = 0.0

        if "results" in result:
            for res in result["results"]:
                if "alternatives" not in res or not res["alternatives"]:
                    continue

                alt = res["alternatives"][0]
                text = alt.get("transcript", "")

                # Extract timing from words if available
                words = alt.get("words", [])
                if words:
                    start_time = self._parse_duration(words[0].get("startTime", "0s"))
                    end_time = self._parse_duration(words[-1].get("endTime", "0s"))

                    word_list = [
                        {
                            "word": w.get("word", ""),
                            "start": self._parse_duration(w.get("startTime", "0s")),
                            "end": self._parse_duration(w.get("endTime", "0s")),
                            "probability": alt.get("confidence", 0.0),
                        }
                        for w in words
                    ]
                else:
                    start_time = total_duration
                    end_time = total_duration + 5.0  # Estimate
                    word_list = []

                segments.append(
                    TranscriptSegment(
                        start=start_time,
                        end=end_time,
                        text=text,
                        words=word_list,
                        confidence=alt.get("confidence", 0.0),
                    )
                )

                total_duration = max(total_duration, end_time)

        # Detect language from response or use configured
        detected_language = language_code.split("-")[0]

        return TranscriptResult(
            segments=segments,
            language=detected_language,
            language_probability=1.0,  # Google doesn't return this
            duration=total_duration,
        )

    def _parse_duration(self, duration_str: str) -> float:
        """Parse Google's duration format (e.g., '1.5s') to seconds."""
        if not duration_str:
            return 0.0
        # Remove 's' suffix and convert to float
        return float(duration_str.rstrip("s"))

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

    def __enter__(self) -> "GoogleTranscriber":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        pass  # No cleanup needed for API-based transcription
