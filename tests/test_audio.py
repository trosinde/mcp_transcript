"""Unit tests for the audio module."""

import os
import tempfile
from pathlib import Path
from unittest.mock import Mock, MagicMock, patch, mock_open

import pytest
from pydub import AudioSegment
from pydub.exceptions import CouldntDecodeError

from mcp_transcript.audio import AudioInfo, AudioProcessor


class TestAudioInfo:
    """Tests for AudioInfo dataclass."""

    def test_audio_info_properties(self):
        """Test AudioInfo dataclass initialization and properties."""
        test_path = Path("/path/to/audio.wav")
        info = AudioInfo(
            path=test_path,
            duration_seconds=125.5,
            channels=2,
            sample_rate=44100,
            format="wav",
        )

        assert info.path == test_path
        assert info.duration_seconds == 125.5
        assert info.channels == 2
        assert info.sample_rate == 44100
        assert info.format == "wav"

    def test_duration_formatted_seconds(self):
        """Test duration_formatted property for seconds."""
        info = AudioInfo(
            path=Path("test.wav"),
            duration_seconds=45.7,
            channels=1,
            sample_rate=16000,
            format="wav",
        )
        assert info.duration_formatted == "45.7 seconds"

    def test_duration_formatted_minutes(self):
        """Test duration_formatted property for minutes."""
        info = AudioInfo(
            path=Path("test.wav"),
            duration_seconds=125.5,
            channels=1,
            sample_rate=16000,
            format="wav",
        )
        # 125.5 seconds = 2.091666... minutes
        assert info.duration_formatted == "2.1 minutes"

    def test_duration_formatted_hours(self):
        """Test duration_formatted property for hours."""
        info = AudioInfo(
            path=Path("test.wav"),
            duration_seconds=7325.0,
            channels=1,
            sample_rate=16000,
            format="wav",
        )
        # 7325 seconds = 2.034722... hours
        assert info.duration_formatted == "2.0 hours"


class TestAudioProcessor:
    """Tests for AudioProcessor class."""

    @pytest.fixture
    def supported_formats(self):
        """Return a tuple of supported audio formats."""
        return (".wav", ".mp3", ".m4a", ".flac", ".ogg")

    @pytest.fixture
    def audio_processor(self, supported_formats):
        """Create an AudioProcessor instance for testing."""
        return AudioProcessor(supported_formats=supported_formats)

    def test_initialization(self, supported_formats):
        """Test AudioProcessor initialization."""
        processor = AudioProcessor(supported_formats=supported_formats)
        assert processor.supported_formats == supported_formats
        assert processor._temp_files == []

    def test_initialization_with_custom_formats(self):
        """Test AudioProcessor initialization with custom supported formats."""
        custom_formats = (".wav", ".mp3")
        processor = AudioProcessor(supported_formats=custom_formats)
        assert processor.supported_formats == custom_formats
        assert processor._temp_files == []

    def test_load_invalid_file_not_exists(self, audio_processor):
        """Test load() raises ValueError when file does not exist."""
        non_existent_file = Path("/nonexistent/audio.wav")

        with pytest.raises(ValueError) as exc_info:
            audio_processor.load(non_existent_file)

        assert "File not found" in str(exc_info.value)

    def test_load_invalid_format(self, audio_processor, temp_dir):
        """Test load() raises ValueError for unsupported format."""
        unsupported_file = temp_dir / "test.xyz"
        unsupported_file.write_text("dummy content")

        with pytest.raises(ValueError) as exc_info:
            audio_processor.load(unsupported_file)

        assert "Unsupported format" in str(exc_info.value)

    def test_load_empty_file(self, audio_processor, temp_dir):
        """Test load() raises ValueError for empty file."""
        empty_file = temp_dir / "empty.wav"
        empty_file.touch()

        with pytest.raises(ValueError) as exc_info:
            audio_processor.load(empty_file)

        assert "File is empty" in str(exc_info.value)

    @patch("mcp_transcript.audio.AudioSegment")
    def test_load_valid_wav_file(self, mock_audio_segment_class, audio_processor, temp_dir):
        """Test load() successfully loads a valid WAV file."""
        # Create a file with content
        wav_file = temp_dir / "test.wav"
        wav_file.write_bytes(b"fake audio data")

        # Mock AudioSegment.from_file to return a mock audio object
        mock_audio = MagicMock()
        mock_audio_segment_class.from_file.return_value = mock_audio

        result = audio_processor.load(wav_file)

        assert result == mock_audio
        mock_audio_segment_class.from_file.assert_called_once_with(
            str(wav_file), format="wav"
        )

    @patch("mcp_transcript.audio.AudioSegment")
    def test_load_valid_mp3_file(self, mock_audio_segment_class, audio_processor, temp_dir):
        """Test load() successfully loads a valid MP3 file."""
        mp3_file = temp_dir / "test.mp3"
        mp3_file.write_bytes(b"fake mp3 data")

        mock_audio = MagicMock()
        mock_audio_segment_class.from_file.return_value = mock_audio

        result = audio_processor.load(mp3_file)

        assert result == mock_audio
        mock_audio_segment_class.from_file.assert_called_once_with(
            str(mp3_file), format="mp3"
        )

    @patch("mcp_transcript.audio.AudioSegment")
    def test_load_m4a_file(self, mock_audio_segment_class, audio_processor, temp_dir):
        """Test load() handles M4A format correctly."""
        m4a_file = temp_dir / "test.m4a"
        m4a_file.write_bytes(b"fake m4a data")

        mock_audio = MagicMock()
        mock_audio_segment_class.from_file.return_value = mock_audio

        result = audio_processor.load(m4a_file)

        assert result == mock_audio
        mock_audio_segment_class.from_file.assert_called_once_with(
            str(m4a_file), format="m4a"
        )

    @patch("mcp_transcript.audio.AudioSegment")
    def test_load_decode_error(self, mock_audio_segment_class, audio_processor, temp_dir):
        """Test load() raises RuntimeError on decode error."""
        wav_file = temp_dir / "corrupt.wav"
        wav_file.write_bytes(b"corrupt audio data")

        mock_audio_segment_class.from_file.side_effect = CouldntDecodeError("Decode failed")

        with pytest.raises(RuntimeError) as exc_info:
            audio_processor.load(wav_file)

        assert "Failed to decode audio file" in str(exc_info.value)
        assert "FFmpeg" in str(exc_info.value)

    @patch("mcp_transcript.audio.AudioSegment")
    def test_load_generic_error(self, mock_audio_segment_class, audio_processor, temp_dir):
        """Test load() raises RuntimeError on generic error."""
        wav_file = temp_dir / "test.wav"
        wav_file.write_bytes(b"fake audio data")

        mock_audio_segment_class.from_file.side_effect = Exception("Unknown error")

        with pytest.raises(RuntimeError) as exc_info:
            audio_processor.load(wav_file)

        assert "Failed to load audio file" in str(exc_info.value)

    @patch("mcp_transcript.audio.AudioSegment")
    def test_get_info(self, mock_audio_segment_class, audio_processor, temp_dir):
        """Test get_info() returns correct AudioInfo."""
        wav_file = temp_dir / "test.wav"
        wav_file.write_bytes(b"fake audio data")

        # Mock the audio segment
        mock_audio = MagicMock()
        mock_audio.__len__.return_value = 5500  # 5.5 seconds in milliseconds
        mock_audio.channels = 2
        mock_audio.frame_rate = 44100
        mock_audio_segment_class.from_file.return_value = mock_audio

        info = audio_processor.get_info(wav_file)

        assert isinstance(info, AudioInfo)
        assert info.path == wav_file
        assert info.duration_seconds == 5.5
        assert info.channels == 2
        assert info.sample_rate == 44100
        assert info.format == "wav"

    @patch("mcp_transcript.audio.AudioSegment")
    def test_get_info_mp3(self, mock_audio_segment_class, audio_processor, temp_dir):
        """Test get_info() with MP3 file."""
        mp3_file = temp_dir / "test.mp3"
        mp3_file.write_bytes(b"fake mp3 data")

        mock_audio = MagicMock()
        mock_audio.__len__.return_value = 120000  # 120 seconds
        mock_audio.channels = 1
        mock_audio.frame_rate = 16000
        mock_audio_segment_class.from_file.return_value = mock_audio

        info = audio_processor.get_info(mp3_file)

        assert info.path == mp3_file
        assert info.duration_seconds == 120.0
        assert info.channels == 1
        assert info.sample_rate == 16000
        assert info.format == "mp3"

    @patch("mcp_transcript.audio.AudioSegment")
    @patch("tempfile.mkstemp")
    def test_convert_to_wav(self, mock_mkstemp, mock_audio_segment_class, audio_processor, temp_dir):
        """Test convert_to_wav() creates a WAV file with correct settings."""
        mp3_file = temp_dir / "test.mp3"
        mp3_file.write_bytes(b"fake mp3 data")

        # Mock the temporary file
        temp_path = str(temp_dir / "temp.wav")
        mock_mkstemp.return_value = (123, temp_path)

        # Mock the audio segment and its conversions
        # The code reassigns audio variable, so we need to chain properly
        mock_audio = MagicMock()
        mock_audio.channels = 2
        mock_audio.frame_rate = 44100

        mock_after_channels = MagicMock()
        mock_after_channels.channels = 1
        mock_after_channels.frame_rate = 44100
        mock_audio.set_channels.return_value = mock_after_channels

        mock_final_audio = MagicMock()
        mock_final_audio.frame_rate = 16000
        mock_after_channels.set_frame_rate.return_value = mock_final_audio

        mock_audio_segment_class.from_file.return_value = mock_audio

        with patch("os.close") as mock_close:
            result = audio_processor.convert_to_wav(mp3_file, sample_rate=16000, channels=1)

        assert result == Path(temp_path)
        assert temp_path in audio_processor._temp_files
        mock_audio.set_channels.assert_called_once_with(1)
        mock_after_channels.set_frame_rate.assert_called_once_with(16000)
        mock_final_audio.export.assert_called_once_with(temp_path, format="wav")
        mock_close.assert_called_once_with(123)

    @patch("mcp_transcript.audio.AudioSegment")
    @patch("tempfile.mkstemp")
    def test_convert_to_wav_no_conversion_needed(self, mock_mkstemp, mock_audio_segment_class, audio_processor, temp_dir):
        """Test convert_to_wav() when audio already has target settings."""
        wav_file = temp_dir / "test.wav"
        wav_file.write_bytes(b"fake wav data")

        temp_path = str(temp_dir / "temp.wav")
        mock_mkstemp.return_value = (123, temp_path)

        # Audio already has correct settings
        mock_audio = MagicMock()
        mock_audio.channels = 1
        mock_audio.frame_rate = 16000
        mock_audio_segment_class.from_file.return_value = mock_audio

        with patch("os.close"):
            result = audio_processor.convert_to_wav(wav_file, sample_rate=16000, channels=1)

        # Should not call conversion methods
        mock_audio.set_channels.assert_not_called()
        mock_audio.set_frame_rate.assert_not_called()
        mock_audio.export.assert_called_once_with(temp_path, format="wav")

    @patch("os.path.exists")
    @patch("os.remove")
    def test_cleanup_removes_temp_files(self, mock_remove, mock_exists, audio_processor):
        """Test cleanup() removes temporary files."""
        temp_files = ["/tmp/temp1.wav", "/tmp/temp2.wav", "/tmp/temp3.wav"]
        audio_processor._temp_files = temp_files.copy()

        mock_exists.return_value = True

        audio_processor.cleanup()

        assert mock_remove.call_count == 3
        assert audio_processor._temp_files == []

    @patch("os.path.exists")
    @patch("os.remove")
    def test_cleanup_skips_nonexistent_files(self, mock_remove, mock_exists, audio_processor):
        """Test cleanup() handles nonexistent files gracefully."""
        audio_processor._temp_files = ["/tmp/temp1.wav", "/tmp/temp2.wav"]

        # First file exists, second doesn't
        mock_exists.side_effect = [True, False]

        audio_processor.cleanup()

        assert mock_remove.call_count == 1
        assert audio_processor._temp_files == []

    @patch("os.path.exists")
    @patch("os.remove")
    def test_cleanup_handles_os_error(self, mock_remove, mock_exists, audio_processor):
        """Test cleanup() handles OS errors gracefully."""
        audio_processor._temp_files = ["/tmp/temp1.wav", "/tmp/temp2.wav"]

        mock_exists.return_value = True
        # First removal fails, second succeeds
        mock_remove.side_effect = [OSError("Permission denied"), None]

        # Should not raise exception
        audio_processor.cleanup()

        assert mock_remove.call_count == 2
        assert audio_processor._temp_files == []

    def test_context_manager_enter(self, audio_processor):
        """Test __enter__() returns self."""
        result = audio_processor.__enter__()
        assert result is audio_processor

    @patch("os.path.exists")
    @patch("os.remove")
    def test_context_manager_exit(self, mock_remove, mock_exists, audio_processor):
        """Test __exit__() calls cleanup()."""
        audio_processor._temp_files = ["/tmp/temp.wav"]
        mock_exists.return_value = True

        audio_processor.__exit__(None, None, None)

        assert audio_processor._temp_files == []
        mock_remove.assert_called_once()

    @patch("mcp_transcript.audio.AudioSegment")
    @patch("tempfile.mkstemp")
    @patch("os.path.exists")
    @patch("os.remove")
    def test_context_manager_full_workflow(self, mock_remove, mock_exists, mock_mkstemp, mock_audio_segment_class, supported_formats, temp_dir):
        """Test context manager usage in a complete workflow."""
        mp3_file = temp_dir / "test.mp3"
        mp3_file.write_bytes(b"fake mp3 data")

        temp_path = str(temp_dir / "temp.wav")
        mock_mkstemp.return_value = (123, temp_path)
        mock_exists.return_value = True

        mock_audio = MagicMock()
        mock_audio.channels = 2
        mock_audio.frame_rate = 44100
        mock_converted = MagicMock()
        mock_audio.set_channels.return_value = mock_converted
        mock_converted.set_frame_rate.return_value = mock_converted
        mock_audio_segment_class.from_file.return_value = mock_audio

        with patch("os.close"):
            with AudioProcessor(supported_formats=supported_formats) as processor:
                result = processor.convert_to_wav(mp3_file)
                assert result == Path(temp_path)
                assert len(processor._temp_files) == 1

        # After exiting context, cleanup should have been called
        mock_remove.assert_called_once_with(temp_path)

    @patch("mcp_transcript.audio.AudioSegment")
    @patch("tempfile.mkstemp")
    def test_multiple_conversions_track_temp_files(self, mock_mkstemp, mock_audio_segment_class, audio_processor, temp_dir):
        """Test that multiple conversions track all temporary files."""
        mp3_file = temp_dir / "test.mp3"
        mp3_file.write_bytes(b"fake mp3 data")

        temp_paths = [
            str(temp_dir / "temp1.wav"),
            str(temp_dir / "temp2.wav"),
            str(temp_dir / "temp3.wav"),
        ]
        mock_mkstemp.side_effect = [(123, temp_paths[0]), (124, temp_paths[1]), (125, temp_paths[2])]

        mock_audio = MagicMock()
        mock_audio.channels = 2
        mock_audio.frame_rate = 44100
        mock_converted = MagicMock()
        mock_audio.set_channels.return_value = mock_converted
        mock_converted.set_frame_rate.return_value = mock_converted
        mock_audio_segment_class.from_file.return_value = mock_audio

        with patch("os.close"):
            audio_processor.convert_to_wav(mp3_file)
            audio_processor.convert_to_wav(mp3_file)
            audio_processor.convert_to_wav(mp3_file)

        assert len(audio_processor._temp_files) == 3
        assert audio_processor._temp_files == temp_paths
