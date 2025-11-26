# Usage Guide

This guide provides comprehensive instructions for using MCP Transcript to transcribe audio files with speaker diarization.

## Table of Contents

- [Basic Usage](#basic-usage)
- [Command Reference](#command-reference)
- [Model Selection](#model-selection)
- [Speaker Diarization](#speaker-diarization)
- [Output Format](#output-format)
- [Working with Different Audio Sources](#working-with-different-audio-sources)
- [Performance Tips](#performance-tips)
- [Examples](#examples)

---

## Basic Usage

### Choosing a Transcription Engine

MCP Transcript supports two transcription engines:

| Engine | Description | Best For |
|--------|-------------|----------|
| `whisper` | Local processing using OpenAI Whisper | Privacy, offline use, long files |
| `google` | Google Cloud Speech-to-Text API | Fast results, no GPU needed |

```bash
# Use default engine (from .env or whisper)
mcp-transcript transcribe recording.mp3

# Explicitly use Google API
mcp-transcript transcribe recording.mp3 --engine google

# Explicitly use local Whisper
mcp-transcript transcribe recording.mp3 --engine whisper
```

### Simple Transcription

```bash
# Transcribe a single file
mcp-transcript transcribe recording.mp3

# Output will be saved as recording.md
```

### Specify Output File

```bash
mcp-transcript transcribe interview.wav -o interview_transcript.md
```

### View Help

```bash
mcp-transcript --help
mcp-transcript transcribe --help
```

---

## Command Reference

### `transcribe` Command

The main command for transcribing audio files.

```bash
mcp-transcript transcribe [OPTIONS] INPUT_FILE
```

#### Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--output` | `-o` | Output markdown file path | `<input>.md` |
| `--engine` | `-e` | Transcription engine: `whisper` or `google` | `whisper` |
| `--model` | `-m` | Whisper model size (whisper engine only) | `base` |
| `--google-api-key` | | Google Cloud API key (google engine only) | From env |
| `--language` | `-l` | Audio language (auto-detect if not set) | Auto |
| `--no-diarize` | | Disable speaker diarization | Enabled |
| `--min-speakers` | | Minimum expected speakers | Auto |
| `--max-speakers` | | Maximum expected speakers | Auto |
| `--no-timestamps` | | Exclude timestamps from output | Included |
| `--device` | | Compute device (whisper engine only) | `auto` |
| `--hf-token` | | HuggingFace token for diarization | From env |
| `--verbose` | `-V` | Enable verbose output | Off |

#### Examples

```bash
# Use a larger model for better accuracy
mcp-transcript transcribe lecture.mp3 -m large-v3

# Specify language (faster than auto-detection)
mcp-transcript transcribe podcast.mp3 -l en

# Disable diarization for single-speaker audio
mcp-transcript transcribe audiobook.mp3 --no-diarize

# Hint the number of speakers
mcp-transcript transcribe meeting.wav --min-speakers 3 --max-speakers 5

# Force CPU processing
mcp-transcript transcribe audio.mp3 --device cpu

# Verbose output for debugging
mcp-transcript transcribe audio.mp3 -V
```

---

### `batch` Command

Process multiple audio files at once.

```bash
mcp-transcript batch [OPTIONS] INPUT_FILES...
```

#### Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--output-dir` | `-d` | Output directory for transcripts | Same as input |
| `--model` | `-m` | Whisper model size | `base` |
| `--no-diarize` | | Disable speaker diarization | Enabled |

#### Examples

```bash
# Process all MP3 files in a directory
mcp-transcript batch *.mp3

# Specify output directory
mcp-transcript batch meeting1.wav meeting2.wav -d transcripts/

# Process with larger model
mcp-transcript batch podcast_*.mp3 -m medium
```

---

### `info` Command

Display system information and check dependencies.

```bash
mcp-transcript info
```

#### Output Explanation

```
+----------------------------------------------+
| MCP Transcript v0.1.0                        |
| Audio transcription with speaker diarization |
+----------------------------------------------+

Python: 3.11.5          # Your Python version
FFmpeg: Available       # Required for audio processing
CUDA: Available         # GPU acceleration (optional)
HuggingFace Token: Set  # Required for diarization
```

---

## Model Selection

### Available Models

| Model | Parameters | Speed | Accuracy | VRAM | Use Case |
|-------|------------|-------|----------|------|----------|
| `tiny` | 39M | Fastest | Low | ~1 GB | Quick drafts, testing |
| `base` | 74M | Fast | Good | ~1 GB | General use (default) |
| `small` | 244M | Medium | Better | ~2 GB | Better accuracy |
| `medium` | 769M | Slow | High | ~5 GB | Professional use |
| `large-v2` | 1550M | Slowest | Highest | ~10 GB | Best accuracy |
| `large-v3` | 1550M | Slowest | Highest | ~10 GB | Latest, best for music |

### Recommendations

| Scenario | Recommended Model |
|----------|-------------------|
| Quick test/draft | `tiny` |
| Daily use, balanced | `base` |
| Important meetings | `small` or `medium` |
| Professional transcription | `large-v2` |
| Music/singing content | `large-v3` |
| Limited GPU memory | `tiny` or `base` |

### Model Selection Examples

```bash
# Quick transcription
mcp-transcript transcribe audio.mp3 -m tiny

# High accuracy for important content
mcp-transcript transcribe deposition.wav -m large-v2

# Best for podcast with music intros
mcp-transcript transcribe podcast.mp3 -m large-v3
```

---

## Speaker Diarization

Speaker diarization identifies and labels different speakers in the audio.

### How It Works

1. Audio is analyzed to detect voice segments
2. Voice characteristics are extracted
3. Segments are clustered by speaker similarity
4. Labels are assigned (SPEAKER_00, SPEAKER_01, etc.)

### Configuration

```bash
# Auto-detect number of speakers
mcp-transcript transcribe meeting.wav

# Specify speaker range
mcp-transcript transcribe interview.wav --min-speakers 2 --max-speakers 2

# Disable diarization
mcp-transcript transcribe lecture.mp3 --no-diarize
```

### Requirements

- HuggingFace token (see [Installation Guide](installation.md))
- Accepted model terms on HuggingFace

### When to Disable Diarization

- Single-speaker audio (audiobooks, lectures)
- When you don't have a HuggingFace token
- When processing speed is critical

---

## Output Format

### Markdown Structure

```markdown
---
title: Transcript - meeting
date: 2024-01-15
source: meeting.mp3
duration: 00:45:32
language: en
speakers: 3
---

# Transcript: meeting

**Source:** meeting.mp3
**Duration:** 45.5 minutes
**Language:** en
**Speakers:** SPEAKER_00, SPEAKER_01, SPEAKER_02
**Generated:** 2024-01-15 14:30:00

---

## Transcript

**[00:00:05] SPEAKER_00:**
Welcome everyone to today's meeting. Let's start with the agenda.

**[00:00:15] SPEAKER_01:**
Thanks for organizing this. I have a few items to add.

**[00:00:28] SPEAKER_02:**
Before we begin, can we discuss the timeline?
```

### YAML Frontmatter

The frontmatter contains metadata that can be parsed by other tools:

| Field | Description |
|-------|-------------|
| `title` | Generated title from filename |
| `date` | Transcription date |
| `source` | Original audio filename |
| `duration` | Audio duration (HH:MM:SS) |
| `language` | Detected/specified language |
| `speakers` | Number of speakers identified |

### Timestamp Format

Timestamps are in `[HH:MM:SS]` format, appearing at the start of each speaker segment.

---

## Working with Different Audio Sources

### Podcasts

```bash
# Multi-speaker podcast
mcp-transcript transcribe podcast.mp3 -m medium

# Solo podcast
mcp-transcript transcribe solo_podcast.mp3 --no-diarize
```

### Meetings

```bash
# Specify expected attendees
mcp-transcript transcribe standup.wav --min-speakers 4 --max-speakers 8

# Conference call (may have background noise)
mcp-transcript transcribe call.mp3 -m medium
```

### Interviews

```bash
# Two-person interview
mcp-transcript transcribe interview.wav --min-speakers 2 --max-speakers 2
```

### Lectures

```bash
# Single speaker, no diarization needed
mcp-transcript transcribe lecture.mp3 --no-diarize -m small
```

### Phone Calls

```bash
# Usually two speakers
mcp-transcript transcribe call.mp3 --max-speakers 2
```

---

## Performance Tips

### GPU Acceleration

GPU significantly speeds up transcription:

```bash
# Auto-detect GPU
mcp-transcript transcribe audio.mp3 --device auto

# Force GPU
mcp-transcript transcribe audio.mp3 --device cuda

# Force CPU (if GPU has issues)
mcp-transcript transcribe audio.mp3 --device cpu
```

### Model Selection for Speed

| Priority | Recommendation |
|----------|----------------|
| Speed | Use `tiny` or `base` |
| Accuracy | Use `medium` or `large-v2` |
| Balance | Use `small` |

### Batch Processing

Process multiple files efficiently:

```bash
# Batch is more efficient than multiple single calls
mcp-transcript batch *.mp3 -m base
```

### Memory Management

For long files or limited RAM:

```bash
# Use smaller model
mcp-transcript transcribe long_audio.mp3 -m tiny

# Disable diarization
mcp-transcript transcribe long_audio.mp3 --no-diarize
```

---

## Examples

### Complete Workflow: Meeting Transcription

```bash
# 1. Check system status
mcp-transcript info

# 2. Transcribe with appropriate settings
mcp-transcript transcribe team_meeting.mp3 \
    -o meetings/2024-01-15_team.md \
    -m small \
    --min-speakers 4 \
    --max-speakers 6 \
    -V

# 3. View output
cat meetings/2024-01-15_team.md
```

### Complete Workflow: Podcast Processing

```bash
# Process all podcast episodes
mcp-transcript batch episodes/*.mp3 \
    -d transcripts/ \
    -m medium

# List generated transcripts
ls transcripts/
```

### Complete Workflow: Interview Series

```bash
# Transcribe with consistent settings
for file in interviews/*.wav; do
    mcp-transcript transcribe "$file" \
        -m small \
        --min-speakers 2 \
        --max-speakers 2
done
```

### Quick Draft Transcription

```bash
# Fast transcription for review
mcp-transcript transcribe audio.mp3 -m tiny --no-diarize
```

### High-Quality Production Transcription

```bash
# Best quality for publication
mcp-transcript transcribe important.wav \
    -m large-v3 \
    -o final_transcript.md \
    -V
```

---

## Next Steps

- Configure default settings in [Configuration Guide](configuration.md)
- Solve common problems in [Troubleshooting Guide](troubleshooting.md)
