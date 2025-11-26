"""Unit tests for configuration management."""

import os
from pathlib import Path
from unittest.mock import patch

import pytest

from mcp_transcript.config import (
    Config,
    TranscriptionConfig,
    DiarizationConfig,
    OutputConfig,
    default_config,
)


class TestTranscriptionConfig:
    """Tests for TranscriptionConfig dataclass."""

    def test_default_values(self):
        """Test that TranscriptionConfig has correct default values."""
        config = TranscriptionConfig()

        assert config.model_size == "base"
        assert config.device == "auto"
        assert config.compute_type == "auto"
        assert config.language is None
        assert config.task == "transcribe"
        assert config.word_timestamps is True
        assert config.vad_filter is True

    def test_custom_values(self):
        """Test that TranscriptionConfig accepts custom values."""
        config = TranscriptionConfig(
            model_size="large-v3",
            device="cuda",
            compute_type="float16",
            language="en",
            task="translate",
            word_timestamps=False,
            vad_filter=False,
        )

        assert config.model_size == "large-v3"
        assert config.device == "cuda"
        assert config.compute_type == "float16"
        assert config.language == "en"
        assert config.task == "translate"
        assert config.word_timestamps is False
        assert config.vad_filter is False

    @pytest.mark.parametrize(
        "model_size",
        ["tiny", "base", "small", "medium", "large-v2", "large-v3"],
    )
    def test_valid_model_sizes(self, model_size):
        """Test that all valid model sizes can be set."""
        config = TranscriptionConfig(model_size=model_size)
        assert config.model_size == model_size

    @pytest.mark.parametrize("device", ["auto", "cpu", "cuda"])
    def test_valid_devices(self, device):
        """Test that all valid devices can be set."""
        config = TranscriptionConfig(device=device)
        assert config.device == device

    @pytest.mark.parametrize("compute_type", ["auto", "int8", "float16", "float32"])
    def test_valid_compute_types(self, compute_type):
        """Test that all valid compute types can be set."""
        config = TranscriptionConfig(compute_type=compute_type)
        assert config.compute_type == compute_type


class TestDiarizationConfig:
    """Tests for DiarizationConfig dataclass."""

    def test_default_values(self):
        """Test that DiarizationConfig has correct default values."""
        config = DiarizationConfig()

        assert config.enabled is True
        assert config.min_speakers is None
        assert config.max_speakers is None
        assert config.huggingface_token is None

    def test_custom_values(self):
        """Test that DiarizationConfig accepts custom values."""
        config = DiarizationConfig(
            enabled=False,
            min_speakers=2,
            max_speakers=5,
            huggingface_token="test_token_12345",
        )

        assert config.enabled is False
        assert config.min_speakers == 2
        assert config.max_speakers == 5
        assert config.huggingface_token == "test_token_12345"

    def test_speaker_count_constraints(self):
        """Test that speaker count constraints can be set."""
        config = DiarizationConfig(min_speakers=1, max_speakers=10)

        assert config.min_speakers == 1
        assert config.max_speakers == 10


class TestOutputConfig:
    """Tests for OutputConfig dataclass."""

    def test_default_values(self):
        """Test that OutputConfig has correct default values."""
        config = OutputConfig()

        assert config.include_timestamps is True
        assert config.timestamp_interval == 0
        assert config.include_metadata is True
        assert config.include_summary is False
        assert config.speaker_labels == {}

    def test_custom_values(self):
        """Test that OutputConfig accepts custom values."""
        speaker_labels = {"SPEAKER_00": "John", "SPEAKER_01": "Jane"}
        config = OutputConfig(
            include_timestamps=False,
            timestamp_interval=30,
            include_metadata=False,
            include_summary=True,
            speaker_labels=speaker_labels,
        )

        assert config.include_timestamps is False
        assert config.timestamp_interval == 30
        assert config.include_metadata is False
        assert config.include_summary is True
        assert config.speaker_labels == speaker_labels

    def test_speaker_labels_default_factory(self):
        """Test that speaker_labels uses default_factory for empty dict."""
        config1 = OutputConfig()
        config2 = OutputConfig()

        # Each instance should have its own dict
        config1.speaker_labels["SPEAKER_00"] = "John"
        assert "SPEAKER_00" not in config2.speaker_labels

    @pytest.mark.parametrize("interval", [0, 10, 30, 60, 120])
    def test_timestamp_intervals(self, interval):
        """Test various timestamp intervals."""
        config = OutputConfig(timestamp_interval=interval)
        assert config.timestamp_interval == interval


class TestConfig:
    """Tests for main Config container."""

    def test_default_values(self):
        """Test that Config has correct default values."""
        config = Config()

        assert isinstance(config.transcription, TranscriptionConfig)
        assert isinstance(config.diarization, DiarizationConfig)
        assert isinstance(config.output, OutputConfig)
        assert config.supported_formats == (
            ".mp3",
            ".wav",
            ".m4a",
            ".flac",
            ".ogg",
            ".webm",
        )

    def test_nested_config_defaults(self):
        """Test that nested configs have their default values."""
        config = Config()

        # TranscriptionConfig defaults
        assert config.transcription.model_size == "base"
        assert config.transcription.device == "auto"

        # DiarizationConfig defaults
        assert config.diarization.enabled is True
        assert config.diarization.huggingface_token is None

        # OutputConfig defaults
        assert config.output.include_timestamps is True
        assert config.output.include_metadata is True

    def test_custom_nested_configs(self):
        """Test that custom nested configs can be provided."""
        transcription = TranscriptionConfig(model_size="large-v3", device="cuda")
        diarization = DiarizationConfig(enabled=False)
        output = OutputConfig(include_summary=True)

        config = Config(
            transcription=transcription, diarization=diarization, output=output
        )

        assert config.transcription.model_size == "large-v3"
        assert config.diarization.enabled is False
        assert config.output.include_summary is True

    @pytest.mark.parametrize(
        "format_ext",
        [".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm"],
    )
    def test_supported_formats(self, format_ext):
        """Test that all supported formats are present."""
        config = Config()
        assert format_ext in config.supported_formats


class TestConfigLoad:
    """Tests for Config.load() method."""

    def test_load_without_env_vars(self):
        """Test loading config without any environment variables."""
        with patch.dict(os.environ, {}, clear=True):
            config = Config.load()

            assert isinstance(config, Config)
            assert config.transcription.model_size == "base"
            assert config.transcription.device == "auto"
            assert config.diarization.huggingface_token is None

    def test_load_with_hf_token_env(self):
        """Test loading config with HF_TOKEN environment variable."""
        test_token = "test_hf_token_12345"
        with patch.dict(os.environ, {"HF_TOKEN": test_token}, clear=True):
            config = Config.load()

            assert config.diarization.huggingface_token == test_token

    def test_load_with_huggingface_token_env(self):
        """Test loading config with HUGGINGFACE_TOKEN environment variable."""
        test_token = "test_huggingface_token_67890"
        with patch.dict(os.environ, {"HUGGINGFACE_TOKEN": test_token}, clear=True):
            config = Config.load()

            assert config.diarization.huggingface_token == test_token

    def test_load_hf_token_priority(self):
        """Test that HF_TOKEN takes priority over HUGGINGFACE_TOKEN."""
        hf_token = "hf_token_primary"
        huggingface_token = "huggingface_token_secondary"

        with patch.dict(
            os.environ,
            {"HF_TOKEN": hf_token, "HUGGINGFACE_TOKEN": huggingface_token},
            clear=True,
        ):
            config = Config.load()

            # HF_TOKEN should take priority (checked first in the code)
            assert config.diarization.huggingface_token == hf_token

    def test_load_with_model_size_env(self):
        """Test loading config with MCP_TRANSCRIPT_MODEL environment variable."""
        with patch.dict(os.environ, {"MCP_TRANSCRIPT_MODEL": "large-v3"}, clear=True):
            config = Config.load()

            assert config.transcription.model_size == "large-v3"

    def test_load_with_device_env(self):
        """Test loading config with MCP_TRANSCRIPT_DEVICE environment variable."""
        with patch.dict(os.environ, {"MCP_TRANSCRIPT_DEVICE": "cuda"}, clear=True):
            config = Config.load()

            assert config.transcription.device == "cuda"

    def test_load_with_all_env_vars(self):
        """Test loading config with all environment variables set."""
        env_vars = {
            "HF_TOKEN": "test_token_all",
            "MCP_TRANSCRIPT_MODEL": "medium",
            "MCP_TRANSCRIPT_DEVICE": "cpu",
        }

        with patch.dict(os.environ, env_vars, clear=True):
            config = Config.load()

            assert config.diarization.huggingface_token == "test_token_all"
            assert config.transcription.model_size == "medium"
            assert config.transcription.device == "cpu"

    def test_load_with_empty_env_vars(self):
        """Test that empty environment variables don't override defaults."""
        with patch.dict(
            os.environ,
            {"HF_TOKEN": "", "MCP_TRANSCRIPT_MODEL": "", "MCP_TRANSCRIPT_DEVICE": ""},
            clear=True,
        ):
            config = Config.load()

            # Empty strings should not override defaults
            # Note: Empty strings are falsy in Python, so they won't pass the "if" checks
            assert config.diarization.huggingface_token is None
            assert config.transcription.model_size == "base"
            assert config.transcription.device == "auto"

    def test_load_with_config_path_parameter(self):
        """Test that config_path parameter is accepted (even if not used)."""
        test_path = Path("/fake/config/path.json")
        with patch.dict(os.environ, {}, clear=True):
            config = Config.load(config_path=test_path)

            # Should still create a valid config
            assert isinstance(config, Config)

    def test_load_returns_new_instance(self):
        """Test that Config.load() returns a new instance each time."""
        with patch.dict(os.environ, {}, clear=True):
            config1 = Config.load()
            config2 = Config.load()

            # Should be different instances
            assert config1 is not config2
            assert config1.transcription is not config2.transcription


class TestDefaultConfig:
    """Tests for the default_config module variable."""

    def test_default_config_exists(self):
        """Test that default_config is defined and is a Config instance."""
        assert default_config is not None
        assert isinstance(default_config, Config)

    def test_default_config_values(self):
        """Test that default_config has expected default values."""
        assert default_config.transcription.model_size == "base"
        assert default_config.diarization.enabled is True
        assert default_config.output.include_timestamps is True
