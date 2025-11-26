"""Unit tests for CLI module."""

import sys
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

import pytest
from click.testing import CliRunner

from mcp_transcript import __version__
from mcp_transcript.cli import main, transcribe, info, batch


@pytest.fixture
def runner():
    """Create a CLI runner for testing."""
    return CliRunner()


@pytest.fixture
def temp_audio_file(tmp_path):
    """Create a temporary audio file for testing."""
    audio_file = tmp_path / "test_audio.mp3"
    audio_file.write_bytes(b"fake audio data")
    return audio_file


@pytest.fixture
def temp_wav_file(tmp_path):
    """Create a temporary WAV file for testing."""
    wav_file = tmp_path / "test_audio.wav"
    wav_file.write_bytes(b"fake wav data")
    return wav_file


@pytest.fixture
def mock_config():
    """Create a mock configuration."""
    with patch("mcp_transcript.cli.Config") as mock:
        config_instance = Mock()
        config_instance.supported_formats = (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm")
        config_instance.transcription = Mock(model_size="base", device="auto")
        config_instance.diarization = Mock(enabled=True)
        config_instance.output = Mock(include_timestamps=True, speaker_labels={})
        mock.load.return_value = config_instance
        yield mock


class TestMainCommand:
    """Tests for the main CLI command."""

    def test_version_flag(self, runner):
        """Test that --version flag shows version."""
        result = runner.invoke(main, ["--version"])

        assert result.exit_code == 0
        assert __version__ in result.output
        assert "mcp-transcript version" in result.output

    def test_version_short_flag(self, runner):
        """Test that -v flag shows version."""
        result = runner.invoke(main, ["-v"])

        assert result.exit_code == 0
        assert __version__ in result.output

    def test_help_flag(self, runner):
        """Test that --help shows help text."""
        result = runner.invoke(main, ["--help"])

        assert result.exit_code == 0
        assert "MCP Transcript" in result.output
        assert "Audio transcription with speaker diarization" in result.output
        assert "transcribe" in result.output
        assert "info" in result.output
        assert "batch" in result.output

    def test_no_command_shows_help(self, runner):
        """Test that invoking main without command shows help."""
        result = runner.invoke(main, [])

        assert result.exit_code == 0
        assert "transcribe" in result.output or "Commands:" in result.output


class TestInfoCommand:
    """Tests for the info command."""

    def test_info_runs_without_error(self, runner):
        """Test that info command runs without error."""
        with patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.get_device_info", return_value={
                 "cuda": False,
                 "cpu": True,
                 "cuda_device_count": 0,
                 "cuda_device_name": None
             }):
            result = runner.invoke(main, ["info"])

        assert result.exit_code == 0
        assert "MCP Transcript" in result.output

    def test_info_shows_python_version(self, runner):
        """Test that info command shows Python version."""
        with patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.get_device_info", return_value={
                 "cuda": False,
                 "cpu": True,
                 "cuda_device_count": 0,
                 "cuda_device_name": None
             }):
            result = runner.invoke(main, ["info"])

        assert result.exit_code == 0
        assert "Python:" in result.output

    def test_info_shows_ffmpeg_available(self, runner):
        """Test that info command shows FFmpeg status when available."""
        with patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.get_device_info", return_value={
                 "cuda": False,
                 "cpu": True,
                 "cuda_device_count": 0,
                 "cuda_device_name": None
             }):
            result = runner.invoke(main, ["info"])

        assert result.exit_code == 0
        assert "FFmpeg:" in result.output
        assert "Available" in result.output

    def test_info_shows_ffmpeg_not_found(self, runner):
        """Test that info command shows FFmpeg status when not found."""
        with patch("mcp_transcript.cli.check_ffmpeg", return_value=False), \
             patch("mcp_transcript.cli.get_device_info", return_value={
                 "cuda": False,
                 "cpu": True,
                 "cuda_device_count": 0,
                 "cuda_device_name": None
             }):
            result = runner.invoke(main, ["info"])

        assert result.exit_code == 0
        assert "FFmpeg:" in result.output
        assert "Not found" in result.output

    def test_info_shows_cuda_status(self, runner):
        """Test that info command shows CUDA status."""
        with patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.get_device_info", return_value={
                 "cuda": True,
                 "cpu": True,
                 "cuda_device_count": 1,
                 "cuda_device_name": "NVIDIA GeForce RTX 3090"
             }):
            result = runner.invoke(main, ["info"])

        assert result.exit_code == 0
        assert "CUDA:" in result.output
        assert "Available" in result.output or "NVIDIA" in result.output

    def test_info_shows_hf_token_status(self, runner):
        """Test that info command shows HuggingFace token status."""
        with patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.get_device_info", return_value={
                 "cuda": False,
                 "cpu": True,
                 "cuda_device_count": 0,
                 "cuda_device_name": None
             }), \
             patch.dict("os.environ", {"HF_TOKEN": "fake_token"}):
            result = runner.invoke(main, ["info"])

        assert result.exit_code == 0
        assert "HuggingFace Token:" in result.output


class TestTranscribeCommand:
    """Tests for the transcribe command."""

    def test_transcribe_validates_input_file_exists(self, runner):
        """Test that transcribe validates input file exists."""
        result = runner.invoke(main, ["transcribe", "nonexistent_file.mp3"])

        # Click will handle file existence validation
        assert result.exit_code != 0

    def test_transcribe_validates_supported_format(self, runner, tmp_path, mock_config):
        """Test that transcribe validates file format is supported."""
        # Create a file with unsupported extension
        unsupported_file = tmp_path / "test.xyz"
        unsupported_file.write_bytes(b"fake data")

        with patch("mcp_transcript.cli.validate_audio_file", return_value=(False, "Unsupported format '.xyz'. Supported: .mp3, .wav, .m4a, .flac, .ogg, .webm")), \
             patch("mcp_transcript.cli.check_ffmpeg", return_value=True):
            result = runner.invoke(main, ["transcribe", str(unsupported_file)])

        assert result.exit_code == 1
        assert "Unsupported format" in result.output or "Error" in result.output

    def test_transcribe_checks_ffmpeg_available(self, runner, temp_audio_file, mock_config):
        """Test that transcribe checks for FFmpeg availability."""
        with patch("mcp_transcript.cli.validate_audio_file", return_value=(True, "")), \
             patch("mcp_transcript.cli.check_ffmpeg", return_value=False):
            result = runner.invoke(main, ["transcribe", str(temp_audio_file)])

        assert result.exit_code == 1
        assert "FFmpeg not found" in result.output

    def test_transcribe_accepts_valid_audio_file(self, runner, temp_audio_file, mock_config):
        """Test that transcribe accepts valid audio file."""
        mock_audio_info = Mock()
        mock_audio_info.duration_formatted = "00:01:30"
        mock_audio_info.format = "mp3"

        mock_transcript = Mock()
        mock_result = Mock()
        mock_result.speakers = ["Speaker 1"]
        mock_result.language = "en"

        with patch("mcp_transcript.cli.validate_audio_file", return_value=(True, "")), \
             patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.AudioProcessor") as mock_audio_proc, \
             patch("mcp_transcript.cli.Transcriber") as mock_transcriber, \
             patch("mcp_transcript.cli.create_diarization_result_without_diarization", return_value=mock_result), \
             patch("mcp_transcript.cli.MarkdownGenerator") as mock_generator:

            # Setup mocks
            mock_audio_proc_instance = MagicMock()
            mock_audio_proc_instance.__enter__.return_value = mock_audio_proc_instance
            mock_audio_proc_instance.get_info.return_value = mock_audio_info
            mock_audio_proc_instance.convert_to_wav.return_value = temp_audio_file
            mock_audio_proc.return_value = mock_audio_proc_instance

            mock_transcriber_instance = MagicMock()
            mock_transcriber_instance.__enter__.return_value = mock_transcriber_instance
            mock_transcriber_instance.transcribe.return_value = mock_transcript
            mock_transcriber.return_value = mock_transcriber_instance

            mock_generator_instance = Mock()
            mock_generator.return_value = mock_generator_instance

            result = runner.invoke(main, ["transcribe", str(temp_audio_file), "--no-diarize"])

        assert result.exit_code == 0
        assert "Success" in result.output or "saved to" in result.output

    def test_transcribe_with_model_option(self, runner, temp_audio_file, mock_config):
        """Test transcribe with --model option."""
        mock_audio_info = Mock()
        mock_audio_info.duration_formatted = "00:01:30"
        mock_audio_info.format = "mp3"

        mock_transcript = Mock()
        mock_result = Mock()
        mock_result.speakers = ["Speaker 1"]
        mock_result.language = "en"

        with patch("mcp_transcript.cli.validate_audio_file", return_value=(True, "")), \
             patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.AudioProcessor") as mock_audio_proc, \
             patch("mcp_transcript.cli.Transcriber") as mock_transcriber, \
             patch("mcp_transcript.cli.create_diarization_result_without_diarization", return_value=mock_result), \
             patch("mcp_transcript.cli.MarkdownGenerator"):

            mock_audio_proc_instance = MagicMock()
            mock_audio_proc_instance.__enter__.return_value = mock_audio_proc_instance
            mock_audio_proc_instance.get_info.return_value = mock_audio_info
            mock_audio_proc_instance.convert_to_wav.return_value = temp_audio_file
            mock_audio_proc.return_value = mock_audio_proc_instance

            mock_transcriber_instance = MagicMock()
            mock_transcriber_instance.__enter__.return_value = mock_transcriber_instance
            mock_transcriber_instance.transcribe.return_value = mock_transcript
            mock_transcriber.return_value = mock_transcriber_instance

            result = runner.invoke(main, ["transcribe", str(temp_audio_file), "--model", "small", "--no-diarize"])

        assert result.exit_code == 0

    def test_transcribe_with_output_option(self, runner, temp_audio_file, tmp_path, mock_config):
        """Test transcribe with --output option."""
        output_file = tmp_path / "custom_output.md"

        mock_audio_info = Mock()
        mock_audio_info.duration_formatted = "00:01:30"
        mock_audio_info.format = "mp3"

        mock_transcript = Mock()
        mock_result = Mock()
        mock_result.speakers = ["Speaker 1"]
        mock_result.language = "en"

        with patch("mcp_transcript.cli.validate_audio_file", return_value=(True, "")), \
             patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.AudioProcessor") as mock_audio_proc, \
             patch("mcp_transcript.cli.Transcriber") as mock_transcriber, \
             patch("mcp_transcript.cli.create_diarization_result_without_diarization", return_value=mock_result), \
             patch("mcp_transcript.cli.MarkdownGenerator"):

            mock_audio_proc_instance = MagicMock()
            mock_audio_proc_instance.__enter__.return_value = mock_audio_proc_instance
            mock_audio_proc_instance.get_info.return_value = mock_audio_info
            mock_audio_proc_instance.convert_to_wav.return_value = temp_audio_file
            mock_audio_proc.return_value = mock_audio_proc_instance

            mock_transcriber_instance = MagicMock()
            mock_transcriber_instance.__enter__.return_value = mock_transcriber_instance
            mock_transcriber_instance.transcribe.return_value = mock_transcript
            mock_transcriber.return_value = mock_transcriber_instance

            result = runner.invoke(main, ["transcribe", str(temp_audio_file), "--output", str(output_file), "--no-diarize"])

        assert result.exit_code == 0

    def test_transcribe_with_language_option(self, runner, temp_audio_file, mock_config):
        """Test transcribe with --language option."""
        mock_audio_info = Mock()
        mock_audio_info.duration_formatted = "00:01:30"
        mock_audio_info.format = "mp3"

        mock_transcript = Mock()
        mock_result = Mock()
        mock_result.speakers = ["Speaker 1"]
        mock_result.language = "en"

        with patch("mcp_transcript.cli.validate_audio_file", return_value=(True, "")), \
             patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.AudioProcessor") as mock_audio_proc, \
             patch("mcp_transcript.cli.Transcriber") as mock_transcriber, \
             patch("mcp_transcript.cli.create_diarization_result_without_diarization", return_value=mock_result), \
             patch("mcp_transcript.cli.MarkdownGenerator"):

            mock_audio_proc_instance = MagicMock()
            mock_audio_proc_instance.__enter__.return_value = mock_audio_proc_instance
            mock_audio_proc_instance.get_info.return_value = mock_audio_info
            mock_audio_proc_instance.convert_to_wav.return_value = temp_audio_file
            mock_audio_proc.return_value = mock_audio_proc_instance

            mock_transcriber_instance = MagicMock()
            mock_transcriber_instance.__enter__.return_value = mock_transcriber_instance
            mock_transcriber_instance.transcribe.return_value = mock_transcript
            mock_transcriber.return_value = mock_transcriber_instance

            result = runner.invoke(main, ["transcribe", str(temp_audio_file), "--language", "en", "--no-diarize"])

        assert result.exit_code == 0

    def test_transcribe_with_no_diarize_flag(self, runner, temp_audio_file, mock_config):
        """Test transcribe with --no-diarize flag."""
        mock_audio_info = Mock()
        mock_audio_info.duration_formatted = "00:01:30"
        mock_audio_info.format = "mp3"

        mock_transcript = Mock()
        mock_result = Mock()
        mock_result.speakers = ["Speaker 1"]
        mock_result.language = "en"

        with patch("mcp_transcript.cli.validate_audio_file", return_value=(True, "")), \
             patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.AudioProcessor") as mock_audio_proc, \
             patch("mcp_transcript.cli.Transcriber") as mock_transcriber, \
             patch("mcp_transcript.cli.create_diarization_result_without_diarization", return_value=mock_result), \
             patch("mcp_transcript.cli.MarkdownGenerator"):

            mock_audio_proc_instance = MagicMock()
            mock_audio_proc_instance.__enter__.return_value = mock_audio_proc_instance
            mock_audio_proc_instance.get_info.return_value = mock_audio_info
            mock_audio_proc_instance.convert_to_wav.return_value = temp_audio_file
            mock_audio_proc.return_value = mock_audio_proc_instance

            mock_transcriber_instance = MagicMock()
            mock_transcriber_instance.__enter__.return_value = mock_transcriber_instance
            mock_transcriber_instance.transcribe.return_value = mock_transcript
            mock_transcriber.return_value = mock_transcriber_instance

            result = runner.invoke(main, ["transcribe", str(temp_audio_file), "--no-diarize"])

        assert result.exit_code == 0

    def test_transcribe_with_speaker_count_options(self, runner, temp_audio_file, mock_config):
        """Test transcribe with --min-speakers and --max-speakers options."""
        mock_audio_info = Mock()
        mock_audio_info.duration_formatted = "00:01:30"
        mock_audio_info.format = "mp3"

        mock_transcript = Mock()
        mock_result = Mock()
        mock_result.speakers = ["Speaker 1", "Speaker 2"]
        mock_result.language = "en"

        with patch("mcp_transcript.cli.validate_audio_file", return_value=(True, "")), \
             patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.AudioProcessor") as mock_audio_proc, \
             patch("mcp_transcript.cli.Transcriber") as mock_transcriber, \
             patch("mcp_transcript.cli.Diarizer") as mock_diarizer, \
             patch("mcp_transcript.cli.MarkdownGenerator"):

            mock_audio_proc_instance = MagicMock()
            mock_audio_proc_instance.__enter__.return_value = mock_audio_proc_instance
            mock_audio_proc_instance.get_info.return_value = mock_audio_info
            mock_audio_proc_instance.convert_to_wav.return_value = temp_audio_file
            mock_audio_proc.return_value = mock_audio_proc_instance

            mock_transcriber_instance = MagicMock()
            mock_transcriber_instance.__enter__.return_value = mock_transcriber_instance
            mock_transcriber_instance.transcribe.return_value = mock_transcript
            mock_transcriber.return_value = mock_transcriber_instance

            mock_diarizer_instance = MagicMock()
            mock_diarizer_instance.__enter__.return_value = mock_diarizer_instance
            mock_diarizer_instance.diarize.return_value = []
            mock_diarizer_instance.align_transcript_with_speakers.return_value = mock_result
            mock_diarizer.return_value = mock_diarizer_instance

            result = runner.invoke(main, ["transcribe", str(temp_audio_file), "--min-speakers", "2", "--max-speakers", "4"])

        assert result.exit_code == 0

    def test_transcribe_with_no_timestamps_flag(self, runner, temp_audio_file, mock_config):
        """Test transcribe with --no-timestamps flag."""
        mock_audio_info = Mock()
        mock_audio_info.duration_formatted = "00:01:30"
        mock_audio_info.format = "mp3"

        mock_transcript = Mock()
        mock_result = Mock()
        mock_result.speakers = ["Speaker 1"]
        mock_result.language = "en"

        with patch("mcp_transcript.cli.validate_audio_file", return_value=(True, "")), \
             patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.AudioProcessor") as mock_audio_proc, \
             patch("mcp_transcript.cli.Transcriber") as mock_transcriber, \
             patch("mcp_transcript.cli.create_diarization_result_without_diarization", return_value=mock_result), \
             patch("mcp_transcript.cli.MarkdownGenerator"):

            mock_audio_proc_instance = MagicMock()
            mock_audio_proc_instance.__enter__.return_value = mock_audio_proc_instance
            mock_audio_proc_instance.get_info.return_value = mock_audio_info
            mock_audio_proc_instance.convert_to_wav.return_value = temp_audio_file
            mock_audio_proc.return_value = mock_audio_proc_instance

            mock_transcriber_instance = MagicMock()
            mock_transcriber_instance.__enter__.return_value = mock_transcriber_instance
            mock_transcriber_instance.transcribe.return_value = mock_transcript
            mock_transcriber.return_value = mock_transcriber_instance

            result = runner.invoke(main, ["transcribe", str(temp_audio_file), "--no-timestamps", "--no-diarize"])

        assert result.exit_code == 0

    def test_transcribe_with_device_option(self, runner, temp_audio_file, mock_config):
        """Test transcribe with --device option."""
        mock_audio_info = Mock()
        mock_audio_info.duration_formatted = "00:01:30"
        mock_audio_info.format = "mp3"

        mock_transcript = Mock()
        mock_result = Mock()
        mock_result.speakers = ["Speaker 1"]
        mock_result.language = "en"

        with patch("mcp_transcript.cli.validate_audio_file", return_value=(True, "")), \
             patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.AudioProcessor") as mock_audio_proc, \
             patch("mcp_transcript.cli.Transcriber") as mock_transcriber, \
             patch("mcp_transcript.cli.create_diarization_result_without_diarization", return_value=mock_result), \
             patch("mcp_transcript.cli.MarkdownGenerator"):

            mock_audio_proc_instance = MagicMock()
            mock_audio_proc_instance.__enter__.return_value = mock_audio_proc_instance
            mock_audio_proc_instance.get_info.return_value = mock_audio_info
            mock_audio_proc_instance.convert_to_wav.return_value = temp_audio_file
            mock_audio_proc.return_value = mock_audio_proc_instance

            mock_transcriber_instance = MagicMock()
            mock_transcriber_instance.__enter__.return_value = mock_transcriber_instance
            mock_transcriber_instance.transcribe.return_value = mock_transcript
            mock_transcriber.return_value = mock_transcriber_instance

            result = runner.invoke(main, ["transcribe", str(temp_audio_file), "--device", "cpu", "--no-diarize"])

        assert result.exit_code == 0

    def test_transcribe_with_verbose_flag(self, runner, temp_audio_file, mock_config):
        """Test transcribe with --verbose flag."""
        mock_audio_info = Mock()
        mock_audio_info.duration_formatted = "00:01:30"
        mock_audio_info.format = "mp3"

        mock_transcript = Mock()
        mock_result = Mock()
        mock_result.speakers = ["Speaker 1"]
        mock_result.language = "en"

        with patch("mcp_transcript.cli.validate_audio_file", return_value=(True, "")), \
             patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.get_device_info", return_value={
                 "cuda": False,
                 "cpu": True,
                 "cuda_device_count": 0,
                 "cuda_device_name": None
             }), \
             patch("mcp_transcript.cli.AudioProcessor") as mock_audio_proc, \
             patch("mcp_transcript.cli.Transcriber") as mock_transcriber, \
             patch("mcp_transcript.cli.create_diarization_result_without_diarization", return_value=mock_result), \
             patch("mcp_transcript.cli.MarkdownGenerator"):

            mock_audio_proc_instance = MagicMock()
            mock_audio_proc_instance.__enter__.return_value = mock_audio_proc_instance
            mock_audio_proc_instance.get_info.return_value = mock_audio_info
            mock_audio_proc_instance.convert_to_wav.return_value = temp_audio_file
            mock_audio_proc.return_value = mock_audio_proc_instance

            mock_transcriber_instance = MagicMock()
            mock_transcriber_instance.__enter__.return_value = mock_transcriber_instance
            mock_transcriber_instance.transcribe.return_value = mock_transcript
            mock_transcriber.return_value = mock_transcriber_instance

            result = runner.invoke(main, ["transcribe", str(temp_audio_file), "--verbose", "--no-diarize"])

        assert result.exit_code == 0

    def test_transcribe_handles_empty_file(self, runner, tmp_path, mock_config):
        """Test that transcribe rejects empty audio files."""
        empty_file = tmp_path / "empty.mp3"
        empty_file.write_bytes(b"")

        with patch("mcp_transcript.cli.validate_audio_file", return_value=(False, f"File is empty: {empty_file}")), \
             patch("mcp_transcript.cli.check_ffmpeg", return_value=True):
            result = runner.invoke(main, ["transcribe", str(empty_file)])

        assert result.exit_code == 1
        assert "Error" in result.output or "empty" in result.output.lower()

    def test_transcribe_handles_exception(self, runner, temp_audio_file, mock_config):
        """Test that transcribe handles exceptions gracefully."""
        with patch("mcp_transcript.cli.validate_audio_file", return_value=(True, "")), \
             patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.AudioProcessor") as mock_audio_proc:

            mock_audio_proc_instance = MagicMock()
            mock_audio_proc_instance.__enter__.side_effect = Exception("Test error")
            mock_audio_proc.return_value = mock_audio_proc_instance

            result = runner.invoke(main, ["transcribe", str(temp_audio_file)])

        assert result.exit_code == 1
        assert "Error" in result.output


class TestBatchCommand:
    """Tests for the batch command."""

    def test_batch_requires_input_files(self, runner):
        """Test that batch command requires input files."""
        result = runner.invoke(main, ["batch"])

        assert result.exit_code == 1
        assert "No input files" in result.output

    def test_batch_processes_multiple_files(self, runner, tmp_path, mock_config):
        """Test that batch command processes multiple files."""
        # Create test files
        file1 = tmp_path / "test1.mp3"
        file1.write_bytes(b"fake audio 1")
        file2 = tmp_path / "test2.mp3"
        file2.write_bytes(b"fake audio 2")

        mock_audio_info = Mock()
        mock_audio_info.duration_formatted = "00:01:30"
        mock_audio_info.format = "mp3"

        mock_transcript = Mock()
        mock_result = Mock()
        mock_result.speakers = ["Speaker 1"]
        mock_result.language = "en"

        with patch("mcp_transcript.cli.validate_audio_file", return_value=(True, "")), \
             patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.AudioProcessor") as mock_audio_proc, \
             patch("mcp_transcript.cli.Transcriber") as mock_transcriber, \
             patch("mcp_transcript.cli.create_diarization_result_without_diarization", return_value=mock_result), \
             patch("mcp_transcript.cli.MarkdownGenerator"):

            mock_audio_proc_instance = MagicMock()
            mock_audio_proc_instance.__enter__.return_value = mock_audio_proc_instance
            mock_audio_proc_instance.get_info.return_value = mock_audio_info
            mock_audio_proc_instance.convert_to_wav.return_value = file1
            mock_audio_proc.return_value = mock_audio_proc_instance

            mock_transcriber_instance = MagicMock()
            mock_transcriber_instance.__enter__.return_value = mock_transcriber_instance
            mock_transcriber_instance.transcribe.return_value = mock_transcript
            mock_transcriber.return_value = mock_transcriber_instance

            result = runner.invoke(main, ["batch", str(file1), str(file2), "--no-diarize"])

        assert "Processing 2 file(s)" in result.output

    def test_batch_with_output_dir(self, runner, tmp_path, mock_config):
        """Test batch command with --output-dir option."""
        file1 = tmp_path / "test1.mp3"
        file1.write_bytes(b"fake audio 1")

        output_dir = tmp_path / "output"

        mock_audio_info = Mock()
        mock_audio_info.duration_formatted = "00:01:30"
        mock_audio_info.format = "mp3"

        mock_transcript = Mock()
        mock_result = Mock()
        mock_result.speakers = ["Speaker 1"]
        mock_result.language = "en"

        with patch("mcp_transcript.cli.validate_audio_file", return_value=(True, "")), \
             patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
             patch("mcp_transcript.cli.AudioProcessor") as mock_audio_proc, \
             patch("mcp_transcript.cli.Transcriber") as mock_transcriber, \
             patch("mcp_transcript.cli.create_diarization_result_without_diarization", return_value=mock_result), \
             patch("mcp_transcript.cli.MarkdownGenerator"):

            mock_audio_proc_instance = MagicMock()
            mock_audio_proc_instance.__enter__.return_value = mock_audio_proc_instance
            mock_audio_proc_instance.get_info.return_value = mock_audio_info
            mock_audio_proc_instance.convert_to_wav.return_value = file1
            mock_audio_proc.return_value = mock_audio_proc_instance

            mock_transcriber_instance = MagicMock()
            mock_transcriber_instance.__enter__.return_value = mock_transcriber_instance
            mock_transcriber_instance.transcribe.return_value = mock_transcript
            mock_transcriber.return_value = mock_transcriber_instance

            result = runner.invoke(main, ["batch", str(file1), "--output-dir", str(output_dir), "--no-diarize"])

        # Check that output directory would be created (mocked)
        assert result.exit_code == 0 or "Processing" in result.output


class TestModelChoices:
    """Tests for model choice validation."""

    def test_valid_model_choices(self, runner, temp_audio_file, mock_config):
        """Test that valid model choices are accepted."""
        valid_models = ["tiny", "base", "small", "medium", "large-v2", "large-v3"]

        for model in valid_models:
            mock_audio_info = Mock()
            mock_audio_info.duration_formatted = "00:01:30"
            mock_audio_info.format = "mp3"

            mock_transcript = Mock()
            mock_result = Mock()
            mock_result.speakers = ["Speaker 1"]
            mock_result.language = "en"

            with patch("mcp_transcript.cli.validate_audio_file", return_value=(True, "")), \
                 patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
                 patch("mcp_transcript.cli.AudioProcessor") as mock_audio_proc, \
                 patch("mcp_transcript.cli.Transcriber") as mock_transcriber, \
                 patch("mcp_transcript.cli.create_diarization_result_without_diarization", return_value=mock_result), \
                 patch("mcp_transcript.cli.MarkdownGenerator"):

                mock_audio_proc_instance = MagicMock()
                mock_audio_proc_instance.__enter__.return_value = mock_audio_proc_instance
                mock_audio_proc_instance.get_info.return_value = mock_audio_info
                mock_audio_proc_instance.convert_to_wav.return_value = temp_audio_file
                mock_audio_proc.return_value = mock_audio_proc_instance

                mock_transcriber_instance = MagicMock()
                mock_transcriber_instance.__enter__.return_value = mock_transcriber_instance
                mock_transcriber_instance.transcribe.return_value = mock_transcript
                mock_transcriber.return_value = mock_transcriber_instance

                result = runner.invoke(main, ["transcribe", str(temp_audio_file), "--model", model, "--no-diarize"])

            assert result.exit_code == 0

    def test_invalid_model_choice(self, runner, temp_audio_file):
        """Test that invalid model choice is rejected."""
        result = runner.invoke(main, ["transcribe", str(temp_audio_file), "--model", "invalid"])

        assert result.exit_code != 0
        assert "Invalid value" in result.output or "invalid choice" in result.output.lower()


class TestDeviceChoices:
    """Tests for device choice validation."""

    def test_valid_device_choices(self, runner, temp_audio_file, mock_config):
        """Test that valid device choices are accepted."""
        valid_devices = ["auto", "cpu", "cuda"]

        for device in valid_devices:
            mock_audio_info = Mock()
            mock_audio_info.duration_formatted = "00:01:30"
            mock_audio_info.format = "mp3"

            mock_transcript = Mock()
            mock_result = Mock()
            mock_result.speakers = ["Speaker 1"]
            mock_result.language = "en"

            with patch("mcp_transcript.cli.validate_audio_file", return_value=(True, "")), \
                 patch("mcp_transcript.cli.check_ffmpeg", return_value=True), \
                 patch("mcp_transcript.cli.AudioProcessor") as mock_audio_proc, \
                 patch("mcp_transcript.cli.Transcriber") as mock_transcriber, \
                 patch("mcp_transcript.cli.create_diarization_result_without_diarization", return_value=mock_result), \
                 patch("mcp_transcript.cli.MarkdownGenerator"):

                mock_audio_proc_instance = MagicMock()
                mock_audio_proc_instance.__enter__.return_value = mock_audio_proc_instance
                mock_audio_proc_instance.get_info.return_value = mock_audio_info
                mock_audio_proc_instance.convert_to_wav.return_value = temp_audio_file
                mock_audio_proc.return_value = mock_audio_proc_instance

                mock_transcriber_instance = MagicMock()
                mock_transcriber_instance.__enter__.return_value = mock_transcriber_instance
                mock_transcriber_instance.transcribe.return_value = mock_transcript
                mock_transcriber.return_value = mock_transcriber_instance

                result = runner.invoke(main, ["transcribe", str(temp_audio_file), "--device", device, "--no-diarize"])

            assert result.exit_code == 0

    def test_invalid_device_choice(self, runner, temp_audio_file):
        """Test that invalid device choice is rejected."""
        result = runner.invoke(main, ["transcribe", str(temp_audio_file), "--device", "gpu"])

        assert result.exit_code != 0
        assert "Invalid value" in result.output or "invalid choice" in result.output.lower()
