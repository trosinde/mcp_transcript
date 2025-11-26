"""Unit tests for the markdown module."""

from pathlib import Path
from unittest.mock import patch
from datetime import datetime

import pytest

from mcp_transcript.markdown import MarkdownOptions, MarkdownGenerator
from mcp_transcript.config import OutputConfig
from mcp_transcript.diarizer import DiarizationResult


class TestMarkdownOptions:
    """Tests for MarkdownOptions dataclass."""

    def test_default_values(self):
        """Test that MarkdownOptions has correct default values."""
        options = MarkdownOptions()

        assert options.include_timestamps is True
        assert options.include_metadata is True
        assert options.include_frontmatter is True
        assert options.timestamp_format == "brackets"
        assert options.group_by_speaker is True

    def test_custom_values(self):
        """Test that MarkdownOptions accepts custom values."""
        options = MarkdownOptions(
            include_timestamps=False,
            include_metadata=False,
            include_frontmatter=False,
            timestamp_format="plain",
            group_by_speaker=False,
        )

        assert options.include_timestamps is False
        assert options.include_metadata is False
        assert options.include_frontmatter is False
        assert options.timestamp_format == "plain"
        assert options.group_by_speaker is False


class TestMarkdownGenerator:
    """Tests for MarkdownGenerator class."""

    def test_init_with_default_config(self):
        """Test MarkdownGenerator initialization with default config."""
        generator = MarkdownGenerator()
        assert generator.config is not None
        assert isinstance(generator.config, OutputConfig)

    def test_init_with_custom_config(self):
        """Test MarkdownGenerator initialization with custom config."""
        config = OutputConfig(include_timestamps=False, include_metadata=False)
        generator = MarkdownGenerator(config)
        assert generator.config == config
        assert generator.config.include_timestamps is False
        assert generator.config.include_metadata is False

    @patch("mcp_transcript.markdown.datetime")
    def test_generate_produces_valid_markdown(
        self, mock_datetime, mock_diarization_result: DiarizationResult, temp_dir: Path
    ):
        """Test that generate() produces valid markdown with frontmatter."""
        # Mock datetime to have consistent timestamps in tests
        mock_now = datetime(2025, 11, 26, 10, 30, 45)
        mock_datetime.now.return_value = mock_now

        generator = MarkdownGenerator()
        source_file = temp_dir / "test_audio.wav"
        source_file.touch()

        markdown = generator.generate(mock_diarization_result, source_file)

        # Check that markdown is a non-empty string
        assert isinstance(markdown, str)
        assert len(markdown) > 0

        # Check for YAML frontmatter
        assert markdown.startswith("---")
        assert "title: Transcript - test_audio" in markdown
        assert "date: 2025-11-26" in markdown
        assert "source: test_audio.wav" in markdown
        assert "duration: 00:00:10" in markdown
        assert "language: en" in markdown
        assert "speakers: 2" in markdown

        # Check for header
        assert "# Transcript: test_audio" in markdown

        # Check for transcript section
        assert "## Transcript" in markdown

        # Check that speaker content is present
        assert "SPEAKER_00" in markdown
        assert "SPEAKER_01" in markdown

    @patch("mcp_transcript.markdown.datetime")
    def test_generate_includes_metadata_section(
        self, mock_datetime, mock_diarization_result: DiarizationResult, temp_dir: Path
    ):
        """Test that generate() includes metadata section."""
        # Mock datetime to have consistent timestamps in tests
        mock_now = datetime(2025, 11, 26, 10, 30, 45)
        mock_datetime.now.return_value = mock_now

        generator = MarkdownGenerator()
        source_file = temp_dir / "test_audio.wav"
        source_file.touch()

        options = MarkdownOptions(include_metadata=True)
        markdown = generator.generate(mock_diarization_result, source_file, options)

        # Check for metadata section content
        assert "**Source:** test_audio.wav" in markdown
        assert "**Duration:** 10.0 seconds" in markdown
        assert "**Language:** en" in markdown
        assert "**Speakers:** SPEAKER_00, SPEAKER_01" in markdown
        assert "**Generated:** 2025-11-26 10:30:45" in markdown

    def test_generate_without_metadata_section(
        self, mock_diarization_result: DiarizationResult, temp_dir: Path
    ):
        """Test that generate() excludes metadata section when disabled."""
        generator = MarkdownGenerator()
        source_file = temp_dir / "test_audio.wav"
        source_file.touch()

        options = MarkdownOptions(include_metadata=False)
        markdown = generator.generate(mock_diarization_result, source_file, options)

        # Check that metadata section is not present
        assert "**Source:**" not in markdown
        assert "**Duration:**" not in markdown
        assert "**Generated:**" not in markdown

    def test_generate_without_frontmatter(
        self, mock_diarization_result: DiarizationResult, temp_dir: Path
    ):
        """Test that generate() excludes frontmatter when disabled."""
        generator = MarkdownGenerator()
        source_file = temp_dir / "test_audio.wav"
        source_file.touch()

        options = MarkdownOptions(include_frontmatter=False)
        markdown = generator.generate(mock_diarization_result, source_file, options)

        # Check that frontmatter is not present
        assert not markdown.startswith("---")
        assert markdown.startswith("# Transcript:")

    def test_generate_grouped_transcript(
        self, mock_diarization_result: DiarizationResult
    ):
        """Test _generate_grouped_transcript() groups consecutive same-speaker segments."""
        generator = MarkdownGenerator()
        options = MarkdownOptions(include_timestamps=True, group_by_speaker=True)

        lines = generator._generate_grouped_transcript(mock_diarization_result, options)

        # Convert to string for easier testing
        transcript = "\n".join(lines)

        # Check that SPEAKER_00's first and third segments are grouped together
        # Since SPEAKER_01 comes in between, they should appear separately
        assert transcript.count("SPEAKER_00") == 2  # Appears twice (first and last)
        assert transcript.count("SPEAKER_01") == 1  # Appears once in the middle

        # Check that the first SPEAKER_00 block only contains the first segment text
        assert "Hello, this is the first segment." in transcript

        # Check that the second SPEAKER_00 block contains the third segment text
        assert "And this is the final segment." in transcript

        # Check that SPEAKER_01 block contains the second segment text
        assert "This is the second segment with more text." in transcript

    def test_generate_grouped_transcript_combines_consecutive(
        self, mock_diarization_result: DiarizationResult
    ):
        """Test that consecutive same-speaker segments are combined."""
        # Modify the result to have consecutive same-speaker segments
        mock_diarization_result.segments[2].speaker = "SPEAKER_01"

        generator = MarkdownGenerator()
        options = MarkdownOptions(include_timestamps=True, group_by_speaker=True)

        lines = generator._generate_grouped_transcript(mock_diarization_result, options)
        transcript = "\n".join(lines)

        # Now SPEAKER_01 should appear only once with both texts combined
        assert transcript.count("SPEAKER_01") == 1

        # Check that both texts are combined
        assert "This is the second segment with more text. And this is the final segment." in transcript

    def test_format_speaker_block_with_timestamps_brackets(
        self, mock_diarization_result: DiarizationResult
    ):
        """Test _format_speaker_block() with timestamps in brackets format."""
        generator = MarkdownGenerator()
        options = MarkdownOptions(
            include_timestamps=True, timestamp_format="brackets"
        )

        lines = generator._format_speaker_block(
            speaker="SPEAKER_00",
            start_time=3.5,
            text="Test text content.",
            options=options,
        )

        # Check format
        assert len(lines) == 3
        assert lines[0] == "**[00:00:03] SPEAKER_00:**"
        assert lines[1] == "Test text content."
        assert lines[2] == ""

    def test_format_speaker_block_with_timestamps_plain(
        self, mock_diarization_result: DiarizationResult
    ):
        """Test _format_speaker_block() with timestamps in plain format."""
        generator = MarkdownGenerator()
        options = MarkdownOptions(include_timestamps=True, timestamp_format="plain")

        lines = generator._format_speaker_block(
            speaker="SPEAKER_01",
            start_time=7.2,
            text="Another test text.",
            options=options,
        )

        # Check format
        assert len(lines) == 3
        assert lines[0] == "**00:00:07 SPEAKER_01:**"
        assert lines[1] == "Another test text."
        assert lines[2] == ""

    def test_format_speaker_block_without_timestamps(
        self, mock_diarization_result: DiarizationResult
    ):
        """Test _format_speaker_block() without timestamps."""
        generator = MarkdownGenerator()
        options = MarkdownOptions(include_timestamps=False)

        lines = generator._format_speaker_block(
            speaker="SPEAKER_00",
            start_time=0.0,
            text="Text without timestamp.",
            options=options,
        )

        # Check format
        assert len(lines) == 3
        assert lines[0] == "**SPEAKER_00:**"
        assert lines[1] == "Text without timestamp."
        assert lines[2] == ""

    def test_format_speaker_block_with_long_text(
        self, mock_diarization_result: DiarizationResult
    ):
        """Test _format_speaker_block() with longer text content."""
        generator = MarkdownGenerator()
        options = MarkdownOptions(include_timestamps=True, timestamp_format="brackets")

        long_text = "This is a much longer piece of text that spans multiple words and should still be formatted correctly in the markdown output."

        lines = generator._format_speaker_block(
            speaker="SPEAKER_00",
            start_time=125.7,
            text=long_text,
            options=options,
        )

        # Check format
        assert len(lines) == 3
        assert lines[0] == "**[00:02:05] SPEAKER_00:**"
        assert lines[1] == long_text
        assert lines[2] == ""

    @patch("mcp_transcript.markdown.datetime")
    def test_write_creates_file(
        self, mock_datetime, mock_diarization_result: DiarizationResult, temp_dir: Path
    ):
        """Test that write() creates file with correct content."""
        # Mock datetime to have consistent timestamps in tests
        mock_now = datetime(2025, 11, 26, 10, 30, 45)
        mock_datetime.now.return_value = mock_now

        generator = MarkdownGenerator()
        source_file = temp_dir / "test_audio.wav"
        source_file.touch()

        output_path = temp_dir / "output" / "transcript.md"

        # Write the markdown file
        generator.write(mock_diarization_result, source_file, output_path)

        # Check that file was created
        assert output_path.exists()
        assert output_path.is_file()

        # Read the file and verify content
        content = output_path.read_text(encoding="utf-8")

        # Check for expected content
        assert "---" in content
        assert "title: Transcript - test_audio" in content
        assert "# Transcript: test_audio" in content
        assert "## Transcript" in content
        assert "SPEAKER_00" in content
        assert "SPEAKER_01" in content

    def test_write_creates_output_directory(
        self, mock_diarization_result: DiarizationResult, temp_dir: Path
    ):
        """Test that write() creates output directory if it doesn't exist."""
        generator = MarkdownGenerator()
        source_file = temp_dir / "test_audio.wav"
        source_file.touch()

        # Use a nested directory that doesn't exist
        output_path = temp_dir / "nested" / "output" / "dir" / "transcript.md"

        # Write the markdown file
        generator.write(mock_diarization_result, source_file, output_path)

        # Check that directory was created
        assert output_path.parent.exists()
        assert output_path.parent.is_dir()

        # Check that file was created
        assert output_path.exists()
        assert output_path.is_file()

    def test_write_with_custom_options(
        self, mock_diarization_result: DiarizationResult, temp_dir: Path
    ):
        """Test that write() respects custom options."""
        generator = MarkdownGenerator()
        source_file = temp_dir / "test_audio.wav"
        source_file.touch()

        output_path = temp_dir / "transcript.md"
        options = MarkdownOptions(
            include_timestamps=False,
            include_metadata=False,
            include_frontmatter=False,
        )

        # Write the markdown file with custom options
        generator.write(mock_diarization_result, source_file, output_path, options)

        # Read the file and verify content respects options
        content = output_path.read_text(encoding="utf-8")

        # Check that optional sections are not present
        assert not content.startswith("---")
        assert "**Source:**" not in content
        assert "[00:00:" not in content  # No timestamps

        # But speaker names and text should still be present
        assert "SPEAKER_00" in content
        assert "SPEAKER_01" in content

    def test_generate_simple_transcript(
        self, mock_diarization_result: DiarizationResult
    ):
        """Test _generate_simple_transcript() creates separate entries for each segment."""
        generator = MarkdownGenerator()
        options = MarkdownOptions(include_timestamps=True, group_by_speaker=False)

        lines = generator._generate_simple_transcript(mock_diarization_result, options)
        transcript = "\n".join(lines)

        # Each segment should appear separately
        # SPEAKER_00 appears in segments 0 and 2
        assert transcript.count("SPEAKER_00") == 2
        # SPEAKER_01 appears in segment 1
        assert transcript.count("SPEAKER_01") == 1

        # Check that texts are not combined
        assert "Hello, this is the first segment." in transcript
        assert "This is the second segment with more text." in transcript
        assert "And this is the final segment." in transcript

    @patch("mcp_transcript.markdown.datetime")
    def test_generate_with_config_defaults(
        self, mock_datetime, mock_diarization_result: DiarizationResult, temp_dir: Path
    ):
        """Test that generate() uses config defaults when no options provided."""
        # Mock datetime
        mock_now = datetime(2025, 11, 26, 10, 30, 45)
        mock_datetime.now.return_value = mock_now

        config = OutputConfig(include_timestamps=False, include_metadata=False)
        generator = MarkdownGenerator(config)
        source_file = temp_dir / "test_audio.wav"
        source_file.touch()

        # Call generate without options (should use config defaults)
        markdown = generator.generate(mock_diarization_result, source_file)

        # Check that config defaults were applied
        assert "[00:00:" not in markdown  # No timestamps
        assert "**Source:**" not in markdown  # No metadata

    @patch("mcp_transcript.markdown.datetime")
    def test_frontmatter_formatting(
        self, mock_datetime, mock_diarization_result: DiarizationResult, temp_dir: Path
    ):
        """Test that frontmatter is properly formatted as YAML."""
        # Mock datetime
        mock_now = datetime(2025, 11, 26, 10, 30, 45)
        mock_datetime.now.return_value = mock_now

        generator = MarkdownGenerator()
        source_file = temp_dir / "my_audio_file.wav"
        source_file.touch()

        lines = generator._generate_frontmatter(mock_diarization_result, source_file)

        # Check YAML structure
        assert lines[0] == "---"
        assert lines[1] == "title: Transcript - my_audio_file"
        assert lines[2] == "date: 2025-11-26"
        assert lines[3] == "source: my_audio_file.wav"
        assert lines[4] == "duration: 00:00:10"
        assert lines[5] == "language: en"
        assert lines[6] == "speakers: 2"
        assert lines[7] == "---"
        assert lines[8] == ""

    @patch("mcp_transcript.markdown.datetime")
    def test_metadata_section_formatting(
        self, mock_datetime, mock_diarization_result: DiarizationResult, temp_dir: Path
    ):
        """Test that metadata section is properly formatted."""
        # Mock datetime
        mock_now = datetime(2025, 11, 26, 15, 45, 30)
        mock_datetime.now.return_value = mock_now

        generator = MarkdownGenerator()
        source_file = temp_dir / "interview.wav"
        source_file.touch()

        lines = generator._generate_metadata(mock_diarization_result, source_file)

        # Check metadata structure
        assert lines[0] == "**Source:** interview.wav"
        assert lines[1] == "**Duration:** 10.0 seconds"
        assert lines[2] == "**Language:** en"
        assert lines[3] == "**Speakers:** SPEAKER_00, SPEAKER_01"
        assert lines[4] == "**Generated:** 2025-11-26 15:45:30"
        assert lines[5] == ""
        assert lines[6] == "---"
        assert lines[7] == ""
