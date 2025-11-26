"""Markdown output generation for transcripts."""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

from mcp_transcript.config import OutputConfig
from mcp_transcript.diarizer import DiarizationResult, DiarizedSegment
from mcp_transcript.utils import format_timestamp, format_duration


@dataclass
class MarkdownOptions:
    """Options for markdown generation."""

    include_timestamps: bool = True
    include_metadata: bool = True
    include_frontmatter: bool = True
    timestamp_format: str = "brackets"  # brackets: [00:00:00], plain: 00:00:00
    group_by_speaker: bool = True  # Group consecutive same-speaker segments


class MarkdownGenerator:
    """Generates markdown output from diarization results."""

    def __init__(self, config: Optional[OutputConfig] = None):
        self.config = config or OutputConfig()

    def generate(
        self,
        result: DiarizationResult,
        source_file: Path,
        options: Optional[MarkdownOptions] = None,
    ) -> str:
        """
        Generate markdown from diarization result.

        Args:
            result: DiarizationResult with speaker-attributed segments
            source_file: Original audio file path
            options: Optional markdown generation options

        Returns:
            Markdown string
        """
        options = options or MarkdownOptions(
            include_timestamps=self.config.include_timestamps,
            include_metadata=self.config.include_metadata,
        )

        lines = []

        # YAML frontmatter
        if options.include_frontmatter:
            lines.extend(self._generate_frontmatter(result, source_file))

        # Header
        lines.append(f"# Transcript: {source_file.stem}")
        lines.append("")

        # Metadata section
        if options.include_metadata:
            lines.extend(self._generate_metadata(result, source_file))

        # Transcript content
        lines.append("## Transcript")
        lines.append("")

        if options.group_by_speaker:
            lines.extend(self._generate_grouped_transcript(result, options))
        else:
            lines.extend(self._generate_simple_transcript(result, options))

        return "\n".join(lines)

    def _generate_frontmatter(
        self,
        result: DiarizationResult,
        source_file: Path,
    ) -> list[str]:
        """Generate YAML frontmatter."""
        now = datetime.now()
        lines = [
            "---",
            f"title: Transcript - {source_file.stem}",
            f"date: {now.strftime('%Y-%m-%d')}",
            f"source: {source_file.name}",
            f"duration: {format_timestamp(result.duration)}",
            f"language: {result.language}",
            f"speakers: {len(result.speakers)}",
            "---",
            "",
        ]
        return lines

    def _generate_metadata(
        self,
        result: DiarizationResult,
        source_file: Path,
    ) -> list[str]:
        """Generate metadata section."""
        now = datetime.now()
        speaker_list = ", ".join(result.speakers)

        lines = [
            f"**Source:** {source_file.name}",
            f"**Duration:** {format_duration(result.duration)}",
            f"**Language:** {result.language}",
            f"**Speakers:** {speaker_list}",
            f"**Generated:** {now.strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "---",
            "",
        ]
        return lines

    def _generate_grouped_transcript(
        self,
        result: DiarizationResult,
        options: MarkdownOptions,
    ) -> list[str]:
        """Generate transcript with consecutive same-speaker segments grouped."""
        lines = []
        current_speaker = None
        current_texts = []
        current_start = 0.0

        for seg in result.segments:
            if seg.speaker != current_speaker:
                # Output previous speaker's text
                if current_speaker is not None:
                    lines.extend(
                        self._format_speaker_block(
                            current_speaker,
                            current_start,
                            " ".join(current_texts),
                            options,
                        )
                    )

                # Start new speaker
                current_speaker = seg.speaker
                current_texts = [seg.text.strip()]
                current_start = seg.start
            else:
                current_texts.append(seg.text.strip())

        # Output last speaker's text
        if current_speaker is not None:
            lines.extend(
                self._format_speaker_block(
                    current_speaker,
                    current_start,
                    " ".join(current_texts),
                    options,
                )
            )

        return lines

    def _generate_simple_transcript(
        self,
        result: DiarizationResult,
        options: MarkdownOptions,
    ) -> list[str]:
        """Generate transcript with each segment separate."""
        lines = []

        for seg in result.segments:
            lines.extend(
                self._format_speaker_block(
                    seg.speaker,
                    seg.start,
                    seg.text.strip(),
                    options,
                )
            )

        return lines

    def _format_speaker_block(
        self,
        speaker: str,
        start_time: float,
        text: str,
        options: MarkdownOptions,
    ) -> list[str]:
        """Format a speaker's block of text."""
        lines = []

        if options.include_timestamps:
            timestamp = format_timestamp(start_time)
            if options.timestamp_format == "brackets":
                lines.append(f"**[{timestamp}] {speaker}:**")
            else:
                lines.append(f"**{timestamp} {speaker}:**")
        else:
            lines.append(f"**{speaker}:**")

        lines.append(text)
        lines.append("")

        return lines

    def write(
        self,
        result: DiarizationResult,
        source_file: Path,
        output_path: Path,
        options: Optional[MarkdownOptions] = None,
    ) -> None:
        """
        Generate and write markdown to file.

        Args:
            result: DiarizationResult with speaker-attributed segments
            source_file: Original audio file path
            output_path: Path to write markdown file
            options: Optional markdown generation options
        """
        markdown = self.generate(result, source_file, options)

        # Ensure output directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)

        output_path.write_text(markdown, encoding="utf-8")
