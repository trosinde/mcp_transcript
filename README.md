# MCP Transcript

<!-- Badges area - Update with actual values when repository is published -->
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## Overview

MCP Transcript is a powerful command-line tool that converts audio files into well-formatted Markdown documents with automatic speaker identification. Built on state-of-the-art speech recognition models, it provides accurate transcription with speaker diarization (voice distinction), making it perfect for meeting notes, interviews, podcasts, and any multi-speaker audio content.

### Two Transcription Engines

MCP Transcript supports two transcription engines:

1. **Whisper (Local)** - Free, runs entirely on your machine using OpenAI's Whisper model
2. **Google Cloud Speech-to-Text (Cloud API)** - Fast cloud-based transcription using Google's API

Both engines output clean, readable Markdown files with timestamps and speaker labels through pyannote.audio for speaker detection.

## Features

- **Dual Engine Support**: Choose between local Whisper or Google Cloud Speech-to-Text API
- **High-Accuracy Transcription**: Powered by OpenAI's Whisper models with multiple size options (tiny to large-v3)
- **Cloud Transcription**: Fast Google Cloud Speech-to-Text API support for quick results
- **Speaker Diarization**: Automatically identifies and labels different speakers in the audio
- **Multiple Audio Formats**: Supports MP3, WAV, M4A, FLAC, OGG, and WEBM
- **Markdown Output**: Generates clean, well-structured Markdown with metadata headers
- **Batch Processing**: Process multiple audio files at once
- **GPU Acceleration**: Automatic CUDA detection for faster processing (Whisper engine)
- **Configurable Timestamps**: Include or exclude timestamps in the output
- **Language Support**: Auto-detection or manual language specification
- **Cross-Platform**: Works on Windows, macOS, and Linux
- **Isolated Environment**: Runs in its own virtual environment to avoid conflicts

## Prerequisites

Before installing MCP Transcript, ensure you have the following:

### Required

1. **Python 3.10 or higher**
   - Download from [python.org](https://www.python.org/downloads/)
   - Standard CPython distribution (the one from python.org)
   - Verify installation: `python --version` or `python3 --version`

2. **FFmpeg**
   - Required for audio format conversion
   - **Windows**: Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH
   - **macOS**: `brew install ffmpeg`
   - **Linux**: `sudo apt install ffmpeg` (Debian/Ubuntu) or `sudo dnf install ffmpeg` (Fedora)
   - Verify installation: `ffmpeg -version`

3. **HuggingFace Token** (for speaker diarization)
   - Create a free account at [huggingface.co](https://huggingface.co)
   - Generate an access token at [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
   - Accept the terms for the pyannote models:
     - [pyannote/speaker-diarization-3.1](https://huggingface.co/pyannote/speaker-diarization-3.1)
     - [pyannote/segmentation-3.0](https://huggingface.co/pyannote/segmentation-3.0)

### Optional

- **CUDA-capable GPU**: For faster processing with Whisper engine (CUDA toolkit required)
- **Google Cloud API Key**: For using Google Speech-to-Text engine
  - Get your API key from [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
  - Enable the Cloud Speech-to-Text API
- **Internet connection**: For initial model downloads (Whisper) or API calls (Google)

## Quick Start

```bash
# 1. Clone or download the repository
git clone https://github.com/mcp-transcript/mcp-transcript.git
cd mcp-transcript

# 2. Run the installation script
# Windows:
install.bat

# Linux/macOS:
chmod +x install.sh
./install.sh

# 3. Set your HuggingFace token (required for diarization)
# Windows:
set HF_TOKEN=your_token_here

# Linux/macOS:
export HF_TOKEN=your_token_here

# 4. Transcribe your first audio file
# Windows:
mcp-transcript.bat recording.mp3 -o transcript.md

# Linux/macOS:
./mcp-transcript recording.mp3 -o transcript.md
```

## Installation

### Automated Installation

MCP Transcript provides automated installation scripts that create an isolated virtual environment and install all dependencies.

#### Windows

1. Open Command Prompt or PowerShell
2. Navigate to the project directory
3. Run the installation script:

```batch
install.bat
```

The script will:
- Check Python version compatibility
- Verify FFmpeg availability
- Create a virtual environment in `.venv`
- Install all Python dependencies
- Create a launcher script `mcp-transcript.bat`
- Download required ML models

#### Linux/macOS

1. Open a terminal
2. Navigate to the project directory
3. Make the script executable and run it:

```bash
chmod +x install.sh
./install.sh
```

The script will:
- Check Python 3.10+ availability
- Verify FFmpeg installation
- Create a virtual environment in `.venv`
- Install all Python dependencies
- Create a launcher script `mcp-transcript`
- Download required ML models

### Verification

After installation, verify everything works:

```bash
# Windows:
mcp-transcript.bat --version

# Linux/macOS:
./mcp-transcript --version
```

You should see the version number displayed.

### Uninstallation

To completely remove MCP Transcript:

```bash
# Windows:
uninstall.bat

# Linux/macOS:
./uninstall.sh
```

This removes the virtual environment and launcher scripts.

## Usage

### Basic Transcription

Transcribe a single audio file with default settings:

```bash
# Windows:
mcp-transcript.bat input.mp3 -o output.md

# Linux/macOS:
./mcp-transcript input.mp3 -o output.md
```

### Command Reference

#### `transcribe` - Transcribe a single audio file

```bash
mcp-transcript transcribe INPUT_FILE [OPTIONS]
```

**Arguments:**
- `INPUT_FILE`: Path to the audio file to transcribe

**Options:**

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--output` | `-o` | Output markdown file path | `input_file.md` |
| `--engine` | `-e` | Transcription engine: `whisper` (local) or `google` (cloud API) | `whisper` |
| `--model` | `-m` | Whisper model size: `tiny`, `base`, `small`, `medium`, `large-v2`, `large-v3` | `base` |
| `--google-api-key` | | Google Cloud API key (for google engine) | From `GOOGLE_API_KEY` env |
| `--language` | `-l` | Audio language (e.g., `en`, `es`, `fr`) | Auto-detect |
| `--no-diarize` | | Disable speaker diarization | Enabled |
| `--min-speakers` | | Minimum number of speakers expected | Auto |
| `--max-speakers` | | Maximum number of speakers expected | Auto |
| `--no-timestamps` | | Exclude timestamps from output | Included |
| `--device` | | Compute device: `auto`, `cpu`, `cuda` (whisper only) | `auto` |
| `--hf-token` | | HuggingFace token for diarization | From `HF_TOKEN` env |
| `--verbose` | `-V` | Verbose output with debugging info | Off |

**Examples:**

```bash
# Basic transcription (uses default engine from .env or whisper)
mcp-transcript transcribe meeting.mp3

# Use Google Cloud Speech-to-Text API
mcp-transcript transcribe meeting.mp3 --engine google

# Use local Whisper with a larger model for better accuracy
mcp-transcript transcribe interview.wav --engine whisper -m large-v2 -o interview.md

# Specify language and speaker count
mcp-transcript transcribe podcast.m4a -l en --min-speakers 2 --max-speakers 3

# CPU-only processing without timestamps (Whisper)
mcp-transcript transcribe lecture.flac --device cpu --no-timestamps

# Disable diarization for single-speaker content
mcp-transcript transcribe monologue.mp3 --no-diarize

# Verbose mode for debugging
mcp-transcript transcribe audio.ogg -V
```

#### `batch` - Process multiple files at once

```bash
mcp-transcript batch FILE1 FILE2 FILE3 ... [OPTIONS]
```

**Arguments:**
- `FILE1 FILE2 ...`: Paths to audio files to transcribe

**Options:**

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--output-dir` | `-d` | Output directory for all transcripts | Same as input files |
| `--engine` | `-e` | Transcription engine: `whisper` or `google` | `whisper` |
| `--model` | `-m` | Whisper model size | `base` |
| `--no-diarize` | | Disable speaker diarization | Enabled |

**Examples:**

```bash
# Process all MP3 files in current directory
mcp-transcript batch *.mp3

# Save all outputs to a specific directory
mcp-transcript batch meeting1.mp3 meeting2.mp3 -d transcripts/

# Use a larger model for batch processing
mcp-transcript batch *.wav -m medium
```

#### `info` - System information and diagnostics

```bash
mcp-transcript info
```

Displays:
- Python version
- FFmpeg availability and version
- CUDA/GPU status
- HuggingFace token status
- Google API key status
- Default transcription engine

**Example output:**

```
Python: 3.11.5
FFmpeg: Available
  ffmpeg version 6.0
CUDA: Available
  Devices: 1
  GPU: NVIDIA GeForce RTX 3080
HuggingFace Token: Set
Google API Key: Set
Default Engine: whisper
```

### Engine Selection Guide

| Engine | Type | Speed | Cost | Best For |
|--------|------|-------|------|----------|
| `whisper` | Local | Depends on hardware | Free | Privacy, offline use, long files |
| `google` | Cloud API | Fast | Pay per use | Quick results, short files |

**Choosing an Engine:**
- **Whisper**: Best for privacy-sensitive content, offline environments, or when processing many files (no API costs)
- **Google**: Best for quick transcriptions, when you don't have a powerful GPU, or for occasional use

### Model Selection Guide (Whisper Engine)

| Model | Size | Speed | Accuracy | Use Case |
|-------|------|-------|----------|----------|
| `tiny` | ~75 MB | Fastest | Basic | Quick drafts, testing |
| `base` | ~150 MB | Fast | Good | General use, default |
| `small` | ~500 MB | Moderate | Better | Professional transcripts |
| `medium` | ~1.5 GB | Slower | Excellent | High accuracy needs |
| `large-v2` | ~3 GB | Slow | Best | Maximum quality |
| `large-v3` | ~3 GB | Slow | Best | Latest, best quality |

**Recommendation**: Start with `base` for testing, use `small` or `medium` for production work.

## Output Format

MCP Transcript generates clean, well-structured Markdown files with the following format:

### Example Output

```markdown
---
title: Transcript - meeting_recording
date: 2025-11-26
source: meeting_recording.mp3
duration: 00:15:32
speakers: 3
---

# Transcript: meeting_recording

**Duration:** 00:15:32
**Speakers:** Speaker 1, Speaker 2, Speaker 3
**Generated:** 2025-11-26 14:30:45

---

## Transcript

**[00:00:00] Speaker 1:**
Good morning everyone. Thank you for joining today's meeting. Let's start by reviewing last week's action items.

**[00:00:15] Speaker 2:**
Sure. I completed the analysis we discussed. The results are quite promising, showing a 20% improvement in efficiency.

**[00:00:35] Speaker 1:**
That's excellent news. Could you share more details about the methodology?

**[00:00:45] Speaker 2:**
Absolutely. We focused on three key areas: process optimization, automation, and resource allocation.

**[00:01:10] Speaker 3:**
I have some questions about the implementation timeline. How long do you estimate this will take?

**[00:01:20] Speaker 2:**
Based on our current resources, I'd estimate about six weeks for full deployment.
```

### Output Structure

1. **YAML Front Matter**: Metadata including title, date, source file, duration, and speaker count
2. **Header Section**: Summary information for quick reference
3. **Transcript Section**: Timestamped dialogue with speaker labels
4. **Automatic Formatting**: Proper spacing, timestamps at regular intervals, clear speaker transitions

## Configuration

MCP Transcript can be configured using environment variables:

### Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `MCP_TRANSCRIPT_ENGINE` | Default transcription engine | `whisper`, `google` |
| `GOOGLE_API_KEY` | Google Cloud API key (for google engine) | `AIzaSy...` |
| `HF_TOKEN` | HuggingFace access token (required for diarization) | `hf_xxxxxxxxxxxxx` |
| `MCP_TRANSCRIPT_MODEL` | Default Whisper model size | `base`, `small`, `medium` |
| `MCP_TRANSCRIPT_DEVICE` | Default compute device | `auto`, `cpu`, `cuda` |
| `HUGGINGFACE_TOKEN` | Alternative name for `HF_TOKEN` | `hf_xxxxxxxxxxxxx` |

### Setting Environment Variables

**Windows (Command Prompt):**
```batch
set HF_TOKEN=your_token_here
set MCP_TRANSCRIPT_MODEL=medium
```

**Windows (PowerShell):**
```powershell
$env:HF_TOKEN="your_token_here"
$env:MCP_TRANSCRIPT_MODEL="medium"
```

**Linux/macOS:**
```bash
export HF_TOKEN=your_token_here
export MCP_TRANSCRIPT_MODEL=medium
```

**Permanent Configuration:**

Create a `.env` file in the project directory (copy from `.env.example`):

```env
# Transcription engine: whisper (local) or google (cloud API)
MCP_TRANSCRIPT_ENGINE=whisper

# Google Cloud API key (required for google engine)
GOOGLE_API_KEY=your_google_api_key_here

# HuggingFace token (required for speaker diarization)
HF_TOKEN=your_huggingface_token_here

# Whisper settings
MCP_TRANSCRIPT_MODEL=base
MCP_TRANSCRIPT_DEVICE=auto
```

**Important:** The `.env` file is in `.gitignore` and will NOT be committed to version control. Never share your API keys publicly.

## Supported Audio Formats

MCP Transcript supports all common audio formats through FFmpeg:

| Format | Extension | Notes |
|--------|-----------|-------|
| MP3 | `.mp3` | Most common, good compression |
| WAV | `.wav` | Uncompressed, best quality |
| M4A | `.m4a` | Apple format, good compression |
| FLAC | `.flac` | Lossless compression |
| OGG | `.ogg` | Open format, good compression |
| WEBM | `.webm` | Web audio format |

All formats are automatically converted to WAV for processing without quality loss.

## Development

### Setting Up Development Environment

1. Clone the repository:
```bash
git clone https://github.com/mcp-transcript/mcp-transcript.git
cd mcp-transcript
```

2. Run the installation script (creates virtual environment):
```bash
# Windows:
install.bat

# Linux/macOS:
./install.sh
```

3. Activate the virtual environment:
```bash
# Windows:
.venv\Scripts\activate

# Linux/macOS:
source .venv/bin/activate
```

4. Install development dependencies:
```bash
pip install -e ".[dev]"
```

### Development Tools

The project uses the following development tools:

- **pytest**: Testing framework
- **pytest-cov**: Code coverage reporting
- **black**: Code formatting
- **ruff**: Fast linting
- **mypy**: Static type checking

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=mcp_transcript --cov-report=html

# Run specific test file
pytest tests/test_transcriber.py

# Verbose output
pytest -v
```

### Code Quality

```bash
# Format code with black
black src/mcp_transcript tests/

# Lint with ruff
ruff check src/mcp_transcript tests/

# Type check with mypy
mypy src/mcp_transcript
```

### Project Structure

```
mcp_transcript/
├── src/mcp_transcript/       # Main package
│   ├── __init__.py          # Package initialization
│   ├── __main__.py          # Entry point
│   ├── cli.py               # Command-line interface
│   ├── transcriber.py       # Whisper integration
│   ├── google_transcriber.py # Google Speech-to-Text integration
│   ├── diarizer.py          # Speaker diarization
│   ├── audio.py             # Audio processing
│   ├── markdown.py          # Output generation
│   ├── config.py            # Configuration
│   └── utils.py             # Utilities
├── tests/                   # Test suite
│   ├── test_cli.py
│   ├── test_transcriber.py
│   ├── test_diarizer.py
│   └── test_data/          # Sample audio files
├── install.bat             # Windows installer
├── install.sh              # Linux/macOS installer
├── pyproject.toml          # Project configuration
└── README.md               # This file
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

The MIT License is a permissive license that allows you to:
- Use the software for commercial purposes
- Modify the software
- Distribute the software
- Use the software privately

With the conditions that:
- The license and copyright notice must be included
- The software is provided "as is" without warranty

## Contributing

Contributions are welcome! Here's how you can help:

### Reporting Issues

If you encounter bugs or have feature requests:

1. Check if the issue already exists in the [Issues](https://github.com/mcp-transcript/mcp-transcript/issues) section
2. If not, create a new issue with:
   - Clear description of the problem
   - Steps to reproduce (for bugs)
   - Expected vs actual behavior
   - Your environment (OS, Python version, audio format)
   - Error messages or logs

### Submitting Changes

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes with clear, descriptive commits
4. Add tests for new functionality
5. Ensure all tests pass: `pytest`
6. Format code: `black src/mcp_transcript tests/`
7. Check linting: `ruff check src/mcp_transcript tests/`
8. Submit a pull request with:
   - Description of changes
   - Why the change is needed
   - How it was tested

### Development Guidelines

- Follow PEP 8 style guidelines (enforced by black and ruff)
- Write docstrings for all public functions and classes
- Add type hints for function parameters and return values
- Maintain test coverage above 80%
- Update documentation for user-facing changes
- Keep commits atomic and well-described

### Code of Conduct

- Be respectful and inclusive
- Welcome newcomers and help them contribute
- Focus on constructive feedback
- Respect differing viewpoints and experiences

---

**Questions?** Open an issue or check the [documentation](https://github.com/mcp-transcript/mcp-transcript#readme).

**Need help?** See the [troubleshooting guide](docs/troubleshooting.md) or run `mcp-transcript info` to check your system setup.
