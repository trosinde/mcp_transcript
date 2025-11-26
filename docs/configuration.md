# Configuration Guide

MCP Transcript provides flexible configuration options through environment variables, command-line arguments, and configuration objects. This guide explains all available configuration options and how to customize the transcription process.

---

## Environment Variables

Environment variables provide a convenient way to set default configuration without passing arguments every time you run the tool.

### HuggingFace Token

**Required for:** Speaker diarization

```bash
# Option 1: HF_TOKEN
export HF_TOKEN="your_huggingface_token_here"

# Option 2: HUGGINGFACE_TOKEN (alternative)
export HUGGINGFACE_TOKEN="your_huggingface_token_here"
```

The diarization models from pyannote.audio require authentication with HuggingFace. To obtain a token:

1. Create a free account at [huggingface.co](https://huggingface.co)
2. Go to Settings > Access Tokens
3. Create a new token with read permissions
4. Accept the terms for pyannote models at [pyannote/speaker-diarization](https://huggingface.co/pyannote/speaker-diarization)

**Note:** If you don't provide a token, diarization will be automatically disabled with a warning message.

### Default Model Size

**Environment Variable:** `MCP_TRANSCRIPT_MODEL`

**Values:** `tiny`, `base`, `small`, `medium`, `large-v2`, `large-v3`

**Default:** `base`

```bash
# Set default model to small for faster processing
export MCP_TRANSCRIPT_MODEL="small"

# Set to large-v3 for maximum accuracy
export MCP_TRANSCRIPT_MODEL="large-v3"
```

This sets the default Whisper model size for all transcriptions. You can still override this with the `--model` command-line option.

### Compute Device

**Environment Variable:** `MCP_TRANSCRIPT_DEVICE`

**Values:** `auto`, `cpu`, `cuda`

**Default:** `auto`

```bash
# Force CPU usage (useful if GPU causes issues)
export MCP_TRANSCRIPT_DEVICE="cpu"

# Force CUDA/GPU usage
export MCP_TRANSCRIPT_DEVICE="cuda"

# Auto-detect (recommended)
export MCP_TRANSCRIPT_DEVICE="auto"
```

The `auto` setting will automatically detect and use GPU acceleration if available, otherwise fall back to CPU.

---

## Using .env Files

For convenience, you can store environment variables in a `.env` file in your project directory or home directory.

### Creating a .env File

Create a file named `.env` in the same directory where you run `mcp-transcript`:

```bash
# Windows
notepad .env

# Linux/macOS
nano .env
```

### Example .env File

```ini
# .env file for MCP Transcript configuration

# HuggingFace authentication token (required for diarization)
HF_TOKEN=hf_your_token_here

# Default Whisper model size
# Options: tiny, base, small, medium, large-v2, large-v3
MCP_TRANSCRIPT_MODEL=base

# Compute device selection
# Options: auto, cpu, cuda
MCP_TRANSCRIPT_DEVICE=auto
```

### Loading .env Files

The `.env` file is automatically loaded when you run MCP Transcript. The application searches for `.env` in:

1. Current working directory
2. Parent directories (up to the root)

**Priority:** Command-line arguments > Environment variables > .env file > Default values

---

## Configuration Options

MCP Transcript uses three main configuration classes that control different aspects of the transcription process.

### TranscriptionConfig

Controls Whisper transcription settings.

#### model_size

**Type:** `str`

**Values:** `tiny`, `base`, `small`, `medium`, `large-v2`, `large-v3`

**Default:** `base`

**CLI Option:** `--model`, `-m`

Selects the Whisper model size. Larger models are more accurate but slower and require more memory.

```bash
# Use tiny model for fast processing
mcp-transcript input.mp3 --model tiny

# Use large-v3 for maximum accuracy
mcp-transcript input.mp3 --model large-v3
```

#### device

**Type:** `str`

**Values:** `auto`, `cpu`, `cuda`

**Default:** `auto`

**CLI Option:** `--device`

Selects the compute device.

```bash
# Force CPU processing
mcp-transcript input.mp3 --device cpu

# Use GPU acceleration
mcp-transcript input.mp3 --device cuda
```

#### compute_type

**Type:** `str`

**Values:** `auto`, `int8`, `float16`, `float32`

**Default:** `auto`

**CLI Option:** Not directly exposed (set via Config)

Controls the numerical precision used for computation:

- `int8`: Fastest, least accurate, smallest memory footprint
- `float16`: Good balance (GPU only)
- `float32`: Most accurate, slowest, largest memory
- `auto`: Automatically selects based on device (int8 for CPU, float16 for GPU)

#### language

**Type:** `Optional[str]`

**Values:** ISO 639-1 language codes (e.g., `en`, `es`, `fr`, `de`, `zh`)

**Default:** `None` (auto-detection)

**CLI Option:** `--language`, `-l`

Specifies the audio language. When set to `None`, Whisper automatically detects the language.

```bash
# Auto-detect language (default)
mcp-transcript input.mp3

# Force English transcription
mcp-transcript input.mp3 --language en

# Force Spanish transcription
mcp-transcript input.mp3 --language es
```

#### task

**Type:** `str`

**Values:** `transcribe`, `translate`

**Default:** `transcribe`

**CLI Option:** Not directly exposed

- `transcribe`: Transcribe audio in its original language
- `translate`: Translate audio to English

#### word_timestamps

**Type:** `bool`

**Default:** `True`

**CLI Option:** Not directly exposed

Enables word-level timestamps for more precise timing information.

#### vad_filter

**Type:** `bool`

**Default:** `True`

**CLI Option:** Not directly exposed

Enables Voice Activity Detection (VAD) filtering to improve accuracy by filtering out non-speech segments.

---

### DiarizationConfig

Controls speaker diarization settings.

#### enabled

**Type:** `bool`

**Default:** `True`

**CLI Option:** `--no-diarize` (flag to disable)

Enables or disables speaker diarization.

```bash
# Enable diarization (default)
mcp-transcript input.mp3

# Disable diarization
mcp-transcript input.mp3 --no-diarize
```

#### min_speakers

**Type:** `Optional[int]`

**Default:** `None` (auto-detect)

**CLI Option:** `--min-speakers`

Sets the minimum expected number of speakers. Helps improve accuracy when you know the speaker count.

```bash
# At least 2 speakers expected
mcp-transcript input.mp3 --min-speakers 2
```

#### max_speakers

**Type:** `Optional[int]`

**Default:** `None` (auto-detect)

**CLI Option:** `--max-speakers`

Sets the maximum expected number of speakers.

```bash
# Between 2 and 4 speakers expected
mcp-transcript input.mp3 --min-speakers 2 --max-speakers 4
```

#### huggingface_token

**Type:** `Optional[str]`

**Default:** `None` (loads from environment)

**CLI Option:** `--hf-token`

Provides the HuggingFace authentication token for diarization models.

```bash
# Pass token via command line
mcp-transcript input.mp3 --hf-token hf_your_token_here
```

---

### OutputConfig

Controls output format and content.

#### include_timestamps

**Type:** `bool`

**Default:** `True`

**CLI Option:** `--no-timestamps` (flag to disable)

Includes timestamps in the output markdown.

```bash
# Include timestamps (default)
mcp-transcript input.mp3

# Exclude timestamps
mcp-transcript input.mp3 --no-timestamps
```

#### timestamp_interval

**Type:** `int`

**Default:** `0` (per segment)

**CLI Option:** Not directly exposed

Controls timestamp frequency:

- `0`: Timestamps at the start of each speaker segment
- `>0`: Timestamps every N seconds

#### include_metadata

**Type:** `bool`

**Default:** `True`

**CLI Option:** Not directly exposed

Includes metadata header (duration, speakers, date) in the output markdown.

#### include_summary

**Type:** `bool`

**Default:** `False`

**CLI Option:** Not directly exposed

Includes an AI-generated summary section (future feature).

#### speaker_labels

**Type:** `dict`

**Default:** `{}` (empty dictionary)

**CLI Option:** Not directly exposed

Maps detected speaker IDs to custom names.

Example programmatic usage:

```python
from mcp_transcript.config import OutputConfig

output_config = OutputConfig(
    speaker_labels={
        "SPEAKER_00": "Alice",
        "SPEAKER_01": "Bob",
        "SPEAKER_02": "Charlie"
    }
)
```

---

## Model Configuration

### Model Sizes and Requirements

| Model | Parameters | English-only | Multilingual | Speed | Memory | Accuracy |
|-------|------------|--------------|--------------|-------|--------|----------|
| tiny | 39M | ✓ | ✓ | Fastest | ~1 GB | Lowest |
| base | 74M | ✓ | ✓ | Fast | ~1 GB | Good |
| small | 244M | ✓ | ✓ | Medium | ~2 GB | Better |
| medium | 769M | ✓ | ✓ | Slow | ~5 GB | Great |
| large-v2 | 1550M | ✗ | ✓ | Slowest | ~10 GB | Best |
| large-v3 | 1550M | ✗ | ✓ | Slowest | ~10 GB | Best |

**Recommendations:**

- **Quick tests:** `tiny` or `base`
- **Production use:** `small` or `medium`
- **Maximum accuracy:** `large-v2` or `large-v3`
- **GPU available:** `medium`, `large-v2`, or `large-v3`
- **CPU only:** `tiny`, `base`, or `small`

### Compute Types

The compute type controls numerical precision during transcription.

#### int8 (8-bit Integer)

- **Pros:** Fastest, smallest memory footprint
- **Cons:** Slightly lower accuracy
- **Best for:** CPU processing, resource-constrained environments
- **Default on:** CPU

```python
config.transcription.compute_type = "int8"
```

#### float16 (16-bit Float)

- **Pros:** Good balance of speed and accuracy
- **Cons:** GPU only (not supported on CPU)
- **Best for:** GPU processing, production use
- **Default on:** CUDA GPU

```python
config.transcription.compute_type = "float16"
```

#### float32 (32-bit Float)

- **Pros:** Maximum accuracy
- **Cons:** Slowest, highest memory usage
- **Best for:** Research, benchmarking
- **Default on:** Never (must be explicitly set)

```python
config.transcription.compute_type = "float32"
```

### Device Selection

#### auto (Recommended)

Automatically detects available hardware and selects the best option:

1. **CUDA GPU available:** Uses GPU with `float16` compute type
2. **CPU only:** Uses CPU with `int8` compute type

```bash
mcp-transcript input.mp3 --device auto
```

#### cpu

Forces CPU processing, useful when:

- GPU drivers are problematic
- Multiple processes need to share GPU
- Debugging GPU-related issues

```bash
mcp-transcript input.mp3 --device cpu
```

#### cuda

Forces GPU processing. Will fail if CUDA is not available.

```bash
mcp-transcript input.mp3 --device cuda
```

**Check GPU availability:**

```bash
mcp-transcript info
```

---

## Output Customization

### Timestamp Options

#### Per-Segment Timestamps (Default)

Each speaker segment includes a timestamp at the beginning:

```markdown
**[00:00:00] Speaker 1:**
This is the first sentence.

**[00:00:15] Speaker 2:**
This is the second sentence.
```

#### No Timestamps

Cleaner output without timing information:

```bash
mcp-transcript input.mp3 --no-timestamps
```

```markdown
**Speaker 1:**
This is the first sentence.

**Speaker 2:**
This is the second sentence.
```

### Metadata Options

#### Default Metadata Header

Every transcript includes a metadata header:

```markdown
---
title: Transcript - meeting.mp3
date: 2025-11-26
source: meeting.mp3
duration: 00:45:32
speakers: 3
---

# Transcript: meeting.mp3

**Duration:** 00:45:32
**Speakers:** Speaker 1, Speaker 2, Speaker 3
**Generated:** 2025-11-26 14:30:45

---
```

This provides context and makes the transcript self-documenting.

### Speaker Labels

#### Default Speaker Names

By default, speakers are labeled as `SPEAKER_00`, `SPEAKER_01`, etc., displayed as `Speaker 1`, `Speaker 2`, etc.

#### Custom Speaker Names (Programmatic)

You can map speaker IDs to custom names programmatically:

```python
from mcp_transcript.config import Config, OutputConfig

config = Config()
config.output = OutputConfig(
    speaker_labels={
        "SPEAKER_00": "Alice Johnson",
        "SPEAKER_01": "Bob Smith",
        "SPEAKER_02": "Charlie Brown"
    }
)
```

**Note:** Currently, custom speaker labels must be set programmatically. A future CLI option may be added:

```bash
# Future feature (not yet implemented)
mcp-transcript input.mp3 --speaker-labels "SPEAKER_00:Alice,SPEAKER_01:Bob"
```

---

## Complete Configuration Example

### Command-Line Example

```bash
# Comprehensive transcription command
mcp-transcript interview.mp3 \
  --output interview.md \
  --model medium \
  --language en \
  --device cuda \
  --min-speakers 2 \
  --max-speakers 2 \
  --hf-token hf_your_token_here \
  --verbose
```

### .env File Example

```ini
# .env - Store sensitive and default configuration

# Authentication
HF_TOKEN=hf_your_actual_token_here

# Defaults
MCP_TRANSCRIPT_MODEL=small
MCP_TRANSCRIPT_DEVICE=auto
```

### Programmatic Configuration Example

```python
from pathlib import Path
from mcp_transcript.config import (
    Config,
    TranscriptionConfig,
    DiarizationConfig,
    OutputConfig
)

# Create comprehensive configuration
config = Config()

# Transcription settings
config.transcription = TranscriptionConfig(
    model_size="medium",
    device="cuda",
    compute_type="float16",
    language="en",
    task="transcribe",
    word_timestamps=True,
    vad_filter=True
)

# Diarization settings
config.diarization = DiarizationConfig(
    enabled=True,
    min_speakers=2,
    max_speakers=4,
    huggingface_token="hf_your_token_here"
)

# Output settings
config.output = OutputConfig(
    include_timestamps=True,
    timestamp_interval=0,
    include_metadata=True,
    include_summary=False,
    speaker_labels={
        "SPEAKER_00": "Interviewer",
        "SPEAKER_01": "Candidate"
    }
)

# Use configuration
# (This example is for documentation; actual CLI usage is recommended)
```

---

## Performance Tuning

### For Speed

- Use `tiny` or `base` model
- Use `cpu` device (or ensure GPU drivers are optimized)
- Disable diarization with `--no-diarize`
- Use `int8` compute type (automatic on CPU)

```bash
mcp-transcript input.mp3 --model tiny --no-diarize
```

### For Accuracy

- Use `large-v3` model
- Use `cuda` device with GPU
- Enable diarization
- Specify language if known
- Set speaker count constraints

```bash
mcp-transcript input.mp3 \
  --model large-v3 \
  --device cuda \
  --language en \
  --min-speakers 2 \
  --max-speakers 3
```

### For Balanced Performance

- Use `small` or `medium` model
- Use `auto` device
- Enable diarization
- Let language auto-detect

```bash
mcp-transcript input.mp3 --model small --device auto
```

---

## Verifying Your Configuration

Check your current system configuration:

```bash
mcp-transcript info
```

This displays:

- Python version
- FFmpeg availability and version
- CUDA/GPU availability and device information
- HuggingFace token status

Example output:

```
============================================
MCP Transcript v1.0.0
Audio transcription with speaker diarization
============================================

Python: 3.11.5

FFmpeg: Available
  ffmpeg version 6.0

CUDA: Available
  Devices: 1
  GPU: NVIDIA GeForce RTX 3080

HuggingFace Token: Set
```

---

## Configuration Precedence

When the same option is specified in multiple places, the following precedence applies (highest to lowest):

1. **Command-line arguments** (e.g., `--model large-v3`)
2. **Environment variables** (e.g., `export MCP_TRANSCRIPT_MODEL=large-v3`)
3. **.env file** (e.g., `MCP_TRANSCRIPT_MODEL=large-v3` in `.env`)
4. **Default values** (e.g., `model_size="base"` in `TranscriptionConfig`)

Example:

```bash
# .env file
MCP_TRANSCRIPT_MODEL=tiny

# Environment variable (overrides .env)
export MCP_TRANSCRIPT_MODEL=base

# Command-line (overrides all)
mcp-transcript input.mp3 --model large-v3
# Result: Uses large-v3
```

---

## Next Steps

- See [Usage Guide](usage.md) for practical examples
- See [Troubleshooting Guide](troubleshooting.md) for common issues
- Check [README](../README.md) for installation instructions
