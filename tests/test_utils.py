"""Unit tests for utility functions."""

import sys
import subprocess
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from mcp_transcript.utils import (
    format_timestamp,
    format_duration,
    check_ffmpeg,
    get_ffmpeg_version,
    check_python_version,
    get_device_info,
    validate_audio_file,
    ensure_output_dir,
)


class TestFormatTimestamp:
    """Tests for format_timestamp function."""

    @pytest.mark.parametrize(
        "seconds,expected",
        [
            (0, "00:00:00"),
            (1, "00:00:01"),
            (30, "00:00:30"),
            (59, "00:00:59"),
            (60, "00:01:00"),
            (61, "00:01:01"),
            (90, "00:01:30"),
            (3600, "01:00:00"),
            (3661, "01:01:01"),
            (7200, "02:00:00"),
            (7384, "02:03:04"),
            (36000, "10:00:00"),
            (86399, "23:59:59"),
        ],
    )
    def test_format_timestamp_various_inputs(self, seconds, expected):
        """Test format_timestamp with various time values."""
        assert format_timestamp(seconds) == expected

    def test_format_timestamp_zero(self):
        """Test format_timestamp with zero seconds."""
        assert format_timestamp(0) == "00:00:00"

    def test_format_timestamp_one_hour(self):
        """Test format_timestamp with exactly one hour."""
        assert format_timestamp(3600) == "01:00:00"

    def test_format_timestamp_one_hour_one_minute_one_second(self):
        """Test format_timestamp with 1 hour, 1 minute, 1 second."""
        assert format_timestamp(3661) == "01:01:01"

    def test_format_timestamp_fractional_seconds(self):
        """Test format_timestamp with fractional seconds (should truncate)."""
        assert format_timestamp(1.9) == "00:00:01"
        assert format_timestamp(59.9) == "00:00:59"
        assert format_timestamp(60.5) == "00:01:00"

    def test_format_timestamp_large_value(self):
        """Test format_timestamp with very large values."""
        # 100 hours
        assert format_timestamp(360000) == "100:00:00"


class TestFormatDuration:
    """Tests for format_duration function."""

    @pytest.mark.parametrize(
        "seconds,expected",
        [
            (0, "0.0 seconds"),
            (1, "1.0 seconds"),
            (30, "30.0 seconds"),
            (45.5, "45.5 seconds"),
            (59, "59.0 seconds"),
            (60, "1.0 minutes"),
            (90, "1.5 minutes"),
            (120, "2.0 minutes"),
            (3600, "1.0 hours"),
            (3660, "1.0 hours"),
            (5400, "1.5 hours"),
            (7200, "2.0 hours"),
        ],
    )
    def test_format_duration_various_inputs(self, seconds, expected):
        """Test format_duration with various duration values."""
        assert format_duration(seconds) == expected

    def test_format_duration_under_one_minute(self):
        """Test format_duration for durations under 1 minute."""
        result = format_duration(30)
        assert result == "30.0 seconds"
        assert "seconds" in result

    def test_format_duration_minutes_range(self):
        """Test format_duration for durations in minutes range."""
        result = format_duration(150)
        assert result == "2.5 minutes"
        assert "minutes" in result

    def test_format_duration_hours_range(self):
        """Test format_duration for durations in hours range."""
        result = format_duration(5400)
        assert result == "1.5 hours"
        assert "hours" in result

    def test_format_duration_fractional_seconds(self):
        """Test format_duration with fractional seconds."""
        result = format_duration(45.7)
        assert "45.7" in result
        assert "seconds" in result


class TestCheckFfmpeg:
    """Tests for check_ffmpeg function."""

    def test_check_ffmpeg_available(self):
        """Test check_ffmpeg when FFmpeg is available."""
        mock_result = MagicMock()
        mock_result.returncode = 0

        with patch("subprocess.run", return_value=mock_result) as mock_run:
            result = check_ffmpeg()

            assert result is True
            mock_run.assert_called_once()
            call_args = mock_run.call_args
            assert call_args[0][0] == ["ffmpeg", "-version"]
            assert call_args[1]["capture_output"] is True
            assert call_args[1]["text"] is True
            assert call_args[1]["timeout"] == 10

    def test_check_ffmpeg_not_found(self):
        """Test check_ffmpeg when FFmpeg is not found."""
        with patch("subprocess.run", side_effect=FileNotFoundError()):
            result = check_ffmpeg()
            assert result is False

    def test_check_ffmpeg_subprocess_error(self):
        """Test check_ffmpeg when subprocess raises an error."""
        with patch("subprocess.run", side_effect=subprocess.SubprocessError()):
            result = check_ffmpeg()
            assert result is False

    def test_check_ffmpeg_non_zero_return(self):
        """Test check_ffmpeg when FFmpeg returns non-zero exit code."""
        mock_result = MagicMock()
        mock_result.returncode = 1

        with patch("subprocess.run", return_value=mock_result):
            result = check_ffmpeg()
            assert result is False


class TestGetFfmpegVersion:
    """Tests for get_ffmpeg_version function."""

    def test_get_ffmpeg_version_success(self):
        """Test get_ffmpeg_version when FFmpeg is available."""
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "ffmpeg version 4.4.2\nConfiguration: ...\n"

        with patch("subprocess.run", return_value=mock_result):
            result = get_ffmpeg_version()

            assert result == "ffmpeg version 4.4.2"

    def test_get_ffmpeg_version_not_found(self):
        """Test get_ffmpeg_version when FFmpeg is not found."""
        with patch("subprocess.run", side_effect=FileNotFoundError()):
            result = get_ffmpeg_version()
            assert result is None

    def test_get_ffmpeg_version_subprocess_error(self):
        """Test get_ffmpeg_version when subprocess raises an error."""
        with patch("subprocess.run", side_effect=subprocess.SubprocessError()):
            result = get_ffmpeg_version()
            assert result is None

    def test_get_ffmpeg_version_non_zero_return(self):
        """Test get_ffmpeg_version when FFmpeg returns non-zero exit code."""
        mock_result = MagicMock()
        mock_result.returncode = 1

        with patch("subprocess.run", return_value=mock_result):
            result = get_ffmpeg_version()
            assert result is None


class TestCheckPythonVersion:
    """Tests for check_python_version function."""

    def test_check_python_version_current(self):
        """Test check_python_version with current Python version."""
        result = check_python_version()
        # Since we're running the tests, Python version should be >= 3.10
        assert isinstance(result, bool)

    @pytest.mark.parametrize(
        "version_info,expected",
        [
            ((3, 10, 0), True),
            ((3, 10, 5), True),
            ((3, 11, 0), True),
            ((3, 12, 0), True),
            ((3, 9, 0), False),
            ((3, 9, 15), False),
            ((3, 8, 0), False),
            ((2, 7, 18), False),
        ],
    )
    def test_check_python_version_various(self, version_info, expected):
        """Test check_python_version with various Python versions."""
        with patch.object(sys, "version_info", version_info):
            result = check_python_version()
            assert result == expected


class TestGetDeviceInfo:
    """Tests for get_device_info function."""

    def test_get_device_info_no_torch(self):
        """Test get_device_info when torch is not available."""
        with patch.dict("sys.modules", {"torch": None}):
            # Force ImportError by making torch import fail
            import sys

            torch_module = sys.modules.get("torch")
            if torch_module:
                with patch("builtins.__import__", side_effect=ImportError()):
                    result = get_device_info()
            else:
                result = get_device_info()

            assert result["cpu"] is True
            assert result["cuda"] is False
            assert result["cuda_device_count"] == 0
            assert result["cuda_device_name"] is None

    def test_get_device_info_torch_no_cuda(self):
        """Test get_device_info when torch is available but CUDA is not."""
        mock_torch = MagicMock()
        mock_torch.cuda.is_available.return_value = False

        # Patch sys.modules before the import happens
        with patch.dict("sys.modules", {"torch": mock_torch}):
            # Force re-import by calling the function
            result = get_device_info()

            assert result["cpu"] is True
            assert result["cuda"] is False
            assert result["cuda_device_count"] == 0
            assert result["cuda_device_name"] is None

    def test_get_device_info_torch_with_cuda(self):
        """Test get_device_info when torch is available with CUDA."""
        mock_torch = MagicMock()
        mock_torch.cuda.is_available.return_value = True
        mock_torch.cuda.device_count.return_value = 2
        mock_torch.cuda.get_device_name.return_value = "NVIDIA GeForce RTX 3080"

        # Patch sys.modules before the import happens
        with patch.dict("sys.modules", {"torch": mock_torch}):
            # Force re-import by calling the function
            result = get_device_info()

            assert result["cpu"] is True
            assert result["cuda"] is True
            assert result["cuda_device_count"] == 2
            assert result["cuda_device_name"] == "NVIDIA GeForce RTX 3080"


class TestValidateAudioFile:
    """Tests for validate_audio_file function."""

    def test_validate_audio_file_valid(self, temp_dir):
        """Test validate_audio_file with a valid audio file."""
        audio_file = temp_dir / "test_audio.wav"
        audio_file.write_text("fake audio data")

        supported_formats = (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm")
        is_valid, error_msg = validate_audio_file(audio_file, supported_formats)

        assert is_valid is True
        assert error_msg == ""

    def test_validate_audio_file_not_found(self, temp_dir):
        """Test validate_audio_file with non-existent file."""
        audio_file = temp_dir / "nonexistent.wav"

        supported_formats = (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm")
        is_valid, error_msg = validate_audio_file(audio_file, supported_formats)

        assert is_valid is False
        assert "File not found" in error_msg
        assert str(audio_file) in error_msg

    def test_validate_audio_file_is_directory(self, temp_dir):
        """Test validate_audio_file with a directory instead of a file."""
        directory = temp_dir / "test_dir"
        directory.mkdir()

        supported_formats = (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm")
        is_valid, error_msg = validate_audio_file(directory, supported_formats)

        assert is_valid is False
        assert "Not a file" in error_msg

    def test_validate_audio_file_unsupported_format(self, temp_dir):
        """Test validate_audio_file with unsupported file format."""
        audio_file = temp_dir / "test_audio.txt"
        audio_file.write_text("not an audio file")

        supported_formats = (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm")
        is_valid, error_msg = validate_audio_file(audio_file, supported_formats)

        assert is_valid is False
        assert "Unsupported format" in error_msg
        assert ".txt" in error_msg

    def test_validate_audio_file_empty_file(self, temp_dir):
        """Test validate_audio_file with an empty file."""
        audio_file = temp_dir / "empty.wav"
        audio_file.touch()  # Create empty file

        supported_formats = (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm")
        is_valid, error_msg = validate_audio_file(audio_file, supported_formats)

        assert is_valid is False
        assert "File is empty" in error_msg

    @pytest.mark.parametrize(
        "extension",
        [".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm"],
    )
    def test_validate_audio_file_supported_formats(self, temp_dir, extension):
        """Test validate_audio_file with all supported formats."""
        audio_file = temp_dir / f"test_audio{extension}"
        audio_file.write_text("fake audio data")

        supported_formats = (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm")
        is_valid, error_msg = validate_audio_file(audio_file, supported_formats)

        assert is_valid is True
        assert error_msg == ""

    def test_validate_audio_file_case_insensitive(self, temp_dir):
        """Test validate_audio_file with uppercase extension."""
        audio_file = temp_dir / "test_audio.WAV"
        audio_file.write_text("fake audio data")

        supported_formats = (".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm")
        is_valid, error_msg = validate_audio_file(audio_file, supported_formats)

        assert is_valid is True
        assert error_msg == ""


class TestEnsureOutputDir:
    """Tests for ensure_output_dir function."""

    def test_ensure_output_dir_creates_directory(self, temp_dir):
        """Test ensure_output_dir creates parent directory if it doesn't exist."""
        output_file = temp_dir / "subdir" / "output.txt"

        # Directory should not exist yet
        assert not output_file.parent.exists()

        ensure_output_dir(output_file)

        # Directory should now exist
        assert output_file.parent.exists()
        assert output_file.parent.is_dir()

    def test_ensure_output_dir_existing_directory(self, temp_dir):
        """Test ensure_output_dir with existing directory."""
        output_file = temp_dir / "output.txt"

        # Directory already exists
        assert output_file.parent.exists()

        # Should not raise an error
        ensure_output_dir(output_file)

        assert output_file.parent.exists()

    def test_ensure_output_dir_nested_directories(self, temp_dir):
        """Test ensure_output_dir creates nested directories."""
        output_file = temp_dir / "level1" / "level2" / "level3" / "output.txt"

        assert not output_file.parent.exists()

        ensure_output_dir(output_file)

        assert output_file.parent.exists()
        assert (temp_dir / "level1").exists()
        assert (temp_dir / "level1" / "level2").exists()
        assert (temp_dir / "level1" / "level2" / "level3").exists()

    def test_ensure_output_dir_with_root_directory(self, temp_dir):
        """Test ensure_output_dir with file in root of temp_dir."""
        output_file = temp_dir / "output.txt"

        # Parent directory (temp_dir) already exists
        ensure_output_dir(output_file)

        # Should not raise an error and directory should still exist
        assert output_file.parent.exists()
