# Troubleshooting Guide

This guide helps you diagnose and resolve common issues with MCP Transcript. Each problem includes symptoms, causes, and step-by-step solutions.

---

## Table of Contents

1. [Installation Issues](#installation-issues)
2. [Runtime Errors](#runtime-errors)
3. [Performance Issues](#performance-issues)
4. [Quality Issues](#quality-issues)
5. [Platform-Specific Issues](#platform-specific-issues)
6. [Getting Help](#getting-help)

---

## Installation Issues

### "Python not found" Error

**Symptoms:**

```
'python' is not recognized as an internal or external command
```

or

```
python: command not found
```

**Cause:** Python is not installed or not in the system PATH.

**Solution:**

**Windows:**

1. Download Python 3.10+ from [python.org](https://www.python.org/downloads/)
2. During installation, check "Add Python to PATH"
3. Restart your terminal/command prompt
4. Verify installation:
   ```bash
   python --version
   ```

**Linux (Ubuntu/Debian):**

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
python3 --version
```

**Linux (Fedora/CentOS):**

```bash
sudo dnf install python3 python3-pip
python3 --version
```

**macOS:**

```bash
# Using Homebrew (recommended)
brew install python@3.11

# Verify
python3 --version
```

**Still not working?**

- Ensure Python version is 3.10 or higher
- Restart your terminal after installation
- On Windows, search for "Environment Variables" and verify Python is in PATH

---

### "pip not found" Error

**Symptoms:**

```
'pip' is not recognized as an internal or external command
```

or

```
pip: command not found
```

**Cause:** pip is not installed or not in PATH.

**Solution:**

**All platforms:**

```bash
# Windows
python -m ensurepip --upgrade

# Linux/macOS
python3 -m ensurepip --upgrade
```

**Verify pip installation:**

```bash
# Windows
python -m pip --version

# Linux/macOS
python3 -m pip --version
```

**Alternative:** Use `python -m pip` instead of `pip` directly:

```bash
python -m pip install -r requirements.txt
```

---

### "FFmpeg not found" Error

**Symptoms:**

```
ERROR: FFmpeg not found. Please install FFmpeg and ensure it's in your PATH.
```

or

```
ffmpeg: command not found
```

**Cause:** FFmpeg is not installed or not accessible in PATH.

**Solution:**

**Windows:**

1. Download FFmpeg from [ffmpeg.org/download.html](https://ffmpeg.org/download.html)
2. Extract the archive (e.g., to `C:\ffmpeg`)
3. Add `C:\ffmpeg\bin` to your PATH:
   - Search for "Environment Variables" in Windows
   - Edit "Path" under System Variables
   - Add new entry: `C:\ffmpeg\bin`
4. Restart terminal
5. Verify:
   ```bash
   ffmpeg -version
   ```

**Windows (Alternative - Using Chocolatey):**

```bash
choco install ffmpeg
```

**Linux (Ubuntu/Debian):**

```bash
sudo apt update
sudo apt install ffmpeg
ffmpeg -version
```

**Linux (Fedora/CentOS):**

```bash
sudo dnf install ffmpeg
ffmpeg -version
```

**macOS (Using Homebrew):**

```bash
brew install ffmpeg
ffmpeg -version
```

---

### Virtual Environment Creation Fails

**Symptoms:**

```
ERROR: Failed to create virtual environment
```

or

```
Error: Command '['/path/.venv/bin/python', '-m', 'ensurepip']' returned non-zero exit status 1.
```

**Cause:** Missing `python3-venv` package (Linux) or disk space issues.

**Solution:**

**Linux:**

```bash
# Install venv package
sudo apt install python3-venv

# Retry installation
./install.sh
```

**All platforms - Check disk space:**

```bash
# Windows
dir

# Linux/macOS
df -h .
```

Ensure you have at least 5 GB of free disk space for models and dependencies.

**All platforms - Clear existing venv:**

```bash
# Windows
rmdir /s /q .venv
install.bat

# Linux/macOS
rm -rf .venv
./install.sh
```

---

### Permission Denied Errors

**Symptoms:**

```
PermissionError: [Errno 13] Permission denied
```

**Cause:** Insufficient permissions or conflicting processes.

**Solution:**

**Do NOT use sudo/administrator** (MCP Transcript should not require elevated privileges)

**Windows:**

1. Ensure you're not installing in a protected directory (e.g., `C:\Program Files`)
2. Install in your user directory (e.g., `C:\Users\YourName\Documents\mcp_transcript`)
3. Check if antivirus is blocking Python/pip

**Linux/macOS:**

1. Ensure you own the installation directory:
   ```bash
   ls -la
   # If needed, take ownership:
   sudo chown -R $USER:$USER .
   ```

2. Install in your home directory, not system directories

**Still having issues?**

Try installing in a fresh directory:

```bash
cd ~
mkdir mcp_transcript_new
cd mcp_transcript_new
# Copy source files and run install script
```

---

### Dependency Installation Fails

**Symptoms:**

```
ERROR: Failed to install dependencies
```

or

```
ERROR: Could not install packages due to an OSError
```

**Cause:** Network issues, proxy restrictions, or conflicting packages.

**Solution:**

**Network issues:**

```bash
# Retry with longer timeout
pip install --timeout=300 -r requirements.txt

# Use alternative PyPI mirror
pip install -i https://pypi.org/simple -r requirements.txt
```

**Proxy environments:**

```bash
# Set proxy
export HTTP_PROXY=http://proxy.example.com:8080
export HTTPS_PROXY=http://proxy.example.com:8080

# Then retry installation
```

**Upgrade pip first:**

```bash
python -m pip install --upgrade pip setuptools wheel
```

**Check specific failing package:**

If a specific package fails (e.g., `torch`), install it separately:

```bash
# Activate virtual environment first
# Windows
.venv\Scripts\activate.bat

# Linux/macOS
source .venv/bin/activate

# Install problematic package separately
pip install torch --extra-index-url https://download.pytorch.org/whl/cpu

# Then retry full installation
pip install -r requirements.txt
```

---

## Runtime Errors

### "HuggingFace token required" Error

**Symptoms:**

```
WARNING: Diarization skipped: HuggingFace token not provided.
Use --hf-token or set HF_TOKEN environment variable.
```

or

```
RuntimeError: HuggingFace token is required for speaker diarization
```

**Cause:** Speaker diarization requires authentication with HuggingFace.

**Solution:**

**Step 1: Obtain a token**

1. Create a free account at [huggingface.co](https://huggingface.co/join)
2. Go to Settings → Access Tokens
3. Click "New token" and select "Read" access
4. Copy the token (starts with `hf_`)

**Step 2: Accept model terms**

Visit and accept terms for these models:
- [pyannote/speaker-diarization](https://huggingface.co/pyannote/speaker-diarization-3.1)
- [pyannote/segmentation-3.0](https://huggingface.co/pyannote/segmentation-3.0)

**Step 3: Set the token**

**Option A: Environment variable (recommended)**

```bash
# Windows (Command Prompt)
set HF_TOKEN=hf_your_token_here

# Windows (PowerShell)
$env:HF_TOKEN="hf_your_token_here"

# Linux/macOS
export HF_TOKEN="hf_your_token_here"
```

**Option B: .env file (persistent)**

Create a file named `.env` in your project directory:

```ini
HF_TOKEN=hf_your_token_here
```

**Option C: Command-line argument**

```bash
mcp-transcript input.mp3 --hf-token hf_your_token_here
```

**Verify token is set:**

```bash
mcp-transcript info
```

Should show: `HuggingFace Token: Set`

**Bypass diarization:**

If you don't need speaker identification:

```bash
mcp-transcript input.mp3 --no-diarize
```

---

### "Model not found" Error

**Symptoms:**

```
RuntimeError: Model 'large-v3' not found
```

or

```
HTTPError: Model download failed
```

**Cause:** Model files failed to download or were corrupted.

**Solution:**

**Clear model cache:**

```bash
# Windows
rmdir /s /q %USERPROFILE%\.cache\huggingface
rmdir /s /q %USERPROFILE%\.cache\whisper

# Linux/macOS
rm -rf ~/.cache/huggingface
rm -rf ~/.cache/whisper
```

**Retry with smaller model first:**

```bash
# Try base model (smaller download)
mcp-transcript input.mp3 --model base
```

**Manual download (if network is restricted):**

For corporate networks with firewall restrictions, download models manually:

1. Download from [HuggingFace Model Hub](https://huggingface.co/models)
2. Place in cache directory (varies by platform)
3. See [HuggingFace documentation](https://huggingface.co/docs/huggingface_hub/guides/download) for details

**Check disk space:**

Models require significant space:
- `tiny`: ~75 MB
- `base`: ~145 MB
- `small`: ~488 MB
- `medium`: ~1.5 GB
- `large-v3`: ~3 GB

```bash
# Check available space
# Windows
dir

# Linux/macOS
df -h ~
```

---

### "CUDA out of memory" Error

**Symptoms:**

```
RuntimeError: CUDA out of memory. Tried to allocate X.XX GiB
```

**Cause:** GPU does not have enough memory for the selected model.

**Solution:**

**Option 1: Use smaller model**

```bash
# Switch from large to medium
mcp-transcript input.mp3 --model medium --device cuda

# Or switch to small
mcp-transcript input.mp3 --model small --device cuda
```

**Option 2: Use CPU instead**

```bash
mcp-transcript input.mp3 --model large-v3 --device cpu
```

CPU processing is slower but has no memory limits.

**Option 3: Close other GPU processes**

```bash
# Windows
nvidia-smi

# Linux/macOS
nvidia-smi
```

Look for other processes using GPU memory and close them.

**Option 4: Use int8 compute type**

```python
# Programmatic configuration
config.transcription.compute_type = "int8"
config.transcription.device = "cuda"
```

This reduces memory usage but requires programmatic configuration (not available via CLI yet).

**GPU memory requirements:**

| Model | VRAM (float16) | VRAM (int8) |
|-------|----------------|-------------|
| tiny | ~1 GB | ~500 MB |
| base | ~1 GB | ~500 MB |
| small | ~2 GB | ~1 GB |
| medium | ~5 GB | ~3 GB |
| large-v3 | ~10 GB | ~6 GB |

---

### "Audio file could not be decoded" Error

**Symptoms:**

```
ERROR: Audio file could not be decoded: input.mp3
```

or

```
RuntimeError: Failed to read audio file
```

**Cause:** Corrupted audio file, unsupported format, or FFmpeg issue.

**Solution:**

**Step 1: Verify FFmpeg**

```bash
ffmpeg -version
```

If FFmpeg is missing, see [FFmpeg not found](#ffmpeg-not-found-error).

**Step 2: Check file format**

```bash
ffmpeg -i input.mp3
```

This shows audio file details. Supported formats:
- MP3, WAV, M4A, FLAC, OGG, WEBM

**Step 3: Convert to WAV**

If the file format is unusual, convert to WAV first:

```bash
ffmpeg -i input.mp3 output.wav
mcp-transcript output.wav
```

**Step 4: Check file corruption**

```bash
# Play the file to verify it's not corrupted
# Windows
start input.mp3

# Linux
vlc input.mp3

# macOS
open input.mp3
```

If the file won't play in media players, it's likely corrupted. Try to obtain the original file.

**Step 5: Check file permissions**

```bash
# Windows
dir input.mp3

# Linux/macOS
ls -l input.mp3
```

Ensure the file is readable.

---

### Empty Output Files

**Symptoms:**

Output markdown file is created but contains no transcript or is very short.

**Cause:** Silent audio, poor audio quality, or language detection failure.

**Solution:**

**Check audio content:**

Play the audio file to verify it contains speech:

```bash
# Windows
start input.mp3

# Linux
vlc input.mp3

# macOS
open input.mp3
```

**Specify language explicitly:**

```bash
# Auto-detection may fail for some accents
mcp-transcript input.mp3 --language en
```

**Use larger model:**

```bash
# Larger models handle difficult audio better
mcp-transcript input.mp3 --model medium
```

**Disable VAD filter:**

Voice Activity Detection may filter out all audio if it's very quiet.

```python
# Programmatic configuration
config.transcription.vad_filter = False
```

**Check audio levels:**

```bash
ffmpeg -i input.mp3 -af volumedetect -f null -
```

Look for `max_volume`. If it's very low (e.g., -40 dB), normalize the audio:

```bash
ffmpeg -i input.mp3 -af "volume=20dB" output_normalized.mp3
mcp-transcript output_normalized.mp3
```

---

## Performance Issues

### Transcription Too Slow

**Symptoms:**

Processing takes much longer than expected (e.g., 1 hour for a 10-minute file).

**Cause:** Large model, CPU processing, or inefficient system configuration.

**Solution:**

**Use smaller model:**

```bash
# Base model is ~5-10x faster than large
mcp-transcript input.mp3 --model base
```

**Enable GPU acceleration:**

```bash
# Check if GPU is available
mcp-transcript info

# Force GPU usage
mcp-transcript input.mp3 --device cuda
```

**Disable diarization:**

Speaker diarization adds significant processing time:

```bash
mcp-transcript input.mp3 --no-diarize
```

**Expected processing speeds:**

| Model | CPU (no GPU) | GPU (CUDA) |
|-------|--------------|------------|
| tiny | 2-4x realtime | 10-20x realtime |
| base | 1-3x realtime | 8-15x realtime |
| small | 0.5-2x realtime | 5-10x realtime |
| medium | 0.3-1x realtime | 3-6x realtime |
| large-v3 | 0.1-0.5x realtime | 1-3x realtime |

*Realtime = 1x means processing a 1-minute audio takes 1 minute*

**Close background applications:**

Free up CPU/GPU resources by closing unnecessary programs.

**Check system load:**

```bash
# Windows
taskmgr

# Linux
htop

# macOS
top
```

---

### High Memory Usage

**Symptoms:**

System becomes slow or unresponsive during processing, or you receive out-of-memory errors.

**Cause:** Large model or insufficient RAM.

**Solution:**

**Use smaller model:**

```bash
mcp-transcript input.mp3 --model tiny
```

**Memory requirements:**

| Model | RAM (CPU) | VRAM (GPU) |
|-------|-----------|------------|
| tiny | ~2 GB | ~1 GB |
| base | ~2 GB | ~1 GB |
| small | ~4 GB | ~2 GB |
| medium | ~8 GB | ~5 GB |
| large-v3 | ~16 GB | ~10 GB |

**Close other applications:**

Free up memory before processing large files.

**Process shorter files:**

Split long audio files into shorter segments:

```bash
# Split audio into 10-minute segments
ffmpeg -i long_input.mp3 -f segment -segment_time 600 -c copy output_%03d.mp3

# Process separately
mcp-transcript output_000.mp3
mcp-transcript output_001.mp3
# ...
```

---

### GPU Not Being Used

**Symptoms:**

GPU usage is 0% during processing, or processing is slow despite having a GPU.

**Cause:** CUDA not installed, wrong device setting, or driver issues.

**Solution:**

**Verify GPU availability:**

```bash
mcp-transcript info
```

Should show:
```
CUDA: Available
Devices: 1
GPU: [Your GPU Name]
```

If it shows `CUDA: Not available`, continue below.

**Install CUDA toolkit:**

Download from [NVIDIA CUDA Toolkit](https://developer.nvidia.com/cuda-downloads)

**Windows:**
1. Download and run the CUDA installer
2. Restart your computer
3. Verify:
   ```bash
   nvidia-smi
   ```

**Linux:**
```bash
# Ubuntu/Debian
sudo apt install nvidia-cuda-toolkit nvidia-driver-525

# Verify
nvidia-smi
```

**Reinstall PyTorch with CUDA support:**

```bash
# Activate virtual environment
# Windows
.venv\Scripts\activate.bat

# Linux/macOS
source .venv/bin/activate

# Reinstall PyTorch with CUDA
pip uninstall torch torchaudio
pip install torch torchaudio --extra-index-url https://download.pytorch.org/whl/cu118
```

**Force CUDA device:**

```bash
mcp-transcript input.mp3 --device cuda
```

If this errors, CUDA is not properly installed.

**Check NVIDIA driver:**

```bash
nvidia-smi
```

Ensure driver version is recent (≥450.80 for CUDA 11).

---

## Quality Issues

### Poor Transcription Accuracy

**Symptoms:**

Many words are transcribed incorrectly, or sentences don't make sense.

**Cause:** Poor audio quality, wrong language, background noise, or model too small.

**Solution:**

**Use larger model:**

```bash
mcp-transcript input.mp3 --model large-v3
```

**Specify language:**

```bash
# English
mcp-transcript input.mp3 --language en

# Spanish
mcp-transcript input.mp3 --language es
```

**Improve audio quality:**

Enhance audio before transcription:

```bash
# Reduce background noise
ffmpeg -i noisy.mp3 -af "highpass=f=200, lowpass=f=3000" clean.mp3

# Normalize volume
ffmpeg -i quiet.mp3 -af "loudnorm" normalized.mp3

# Transcribe enhanced audio
mcp-transcript clean.mp3
```

**Check audio quality:**

- **Sample rate:** At least 16 kHz (Whisper expects 16 kHz)
- **Bit rate:** At least 128 kbps for MP3
- **Background noise:** Minimize if possible

**Use better source:**

If possible, obtain a higher-quality recording:
- Use lossless format (FLAC, WAV) instead of compressed (MP3)
- Record at higher sample rates (44.1 kHz or 48 kHz)
- Use noise-canceling microphone

---

### Wrong Speaker Identification

**Symptoms:**

Speakers are confused, or speaker changes are not detected.

**Cause:** Similar voices, overlapping speech, or poor audio quality.

**Solution:**

**Specify speaker count:**

```bash
# If you know there are exactly 2 speakers
mcp-transcript input.mp3 --min-speakers 2 --max-speakers 2
```

**Ensure HuggingFace token is set:**

```bash
mcp-transcript info
```

Should show: `HuggingFace Token: Set`

**Use better audio:**

Speaker diarization works best with:
- Clear separation between speakers
- Minimal overlapping speech
- Good audio quality
- Distinct speaker characteristics

**Disable diarization if problematic:**

```bash
mcp-transcript input.mp3 --no-diarize
```

**Manual post-processing:**

If diarization is inaccurate, transcribe without it and manually identify speakers:

```bash
mcp-transcript input.mp3 --no-diarize -o raw_transcript.md
# Then manually edit raw_transcript.md to add speaker labels
```

---

### Missing Timestamps

**Symptoms:**

Output does not include timestamps, even though they're expected.

**Cause:** `--no-timestamps` flag was used, or output configuration is incorrect.

**Solution:**

**Remove --no-timestamps flag:**

```bash
# Incorrect
mcp-transcript input.mp3 --no-timestamps

# Correct
mcp-transcript input.mp3
```

**Verify output file:**

Open the generated markdown file and look for timestamp markers:

```markdown
**[00:00:00] Speaker 1:**
```

If timestamps are missing, check that word_timestamps is enabled:

```python
# Programmatic configuration
config.transcription.word_timestamps = True
```

**Re-transcribe:**

```bash
mcp-transcript input.mp3 --output output_with_timestamps.md
```

---

## Platform-Specific Issues

### Windows-Specific Issues

#### Antivirus Blocking Installation

**Symptoms:**

Installation fails with access denied errors, or `.venv` folder disappears.

**Solution:**

Add exception to antivirus:

1. Open Windows Security
2. Go to Virus & threat protection → Manage settings
3. Scroll to Exclusions → Add or remove exclusions
4. Add folder: `C:\Users\YourName\...\mcp_transcript`

#### Long Path Names

**Symptoms:**

```
FileNotFoundError: [Errno 2] No such file or directory: 'C:\...\very\long\path\...'
```

**Solution:**

Enable long paths in Windows:

1. Run `regedit` as administrator
2. Navigate to: `HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\FileSystem`
3. Set `LongPathsEnabled` to `1`
4. Restart computer

Or install in shorter path:

```bash
mkdir C:\mcp
cd C:\mcp
# Copy files and install here
```

#### PowerShell Execution Policy

**Symptoms:**

```
cannot be loaded because running scripts is disabled on this system
```

**Solution:**

```powershell
# Run PowerShell as Administrator
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

### Linux-Specific Issues

#### Missing Development Headers

**Symptoms:**

```
fatal error: Python.h: No such file or directory
```

**Solution:**

```bash
# Ubuntu/Debian
sudo apt install python3-dev build-essential

# Fedora/CentOS
sudo dnf install python3-devel gcc gcc-c++
```

#### GLIBC Version Issues

**Symptoms:**

```
ImportError: /lib/x86_64-linux-gnu/libc.so.6: version 'GLIBC_2.XX' not found
```

**Solution:**

Update your system:

```bash
# Ubuntu/Debian
sudo apt update
sudo apt upgrade

# If still issues, you may need to upgrade Ubuntu version
```

Or use older package versions compatible with your GLIBC.

---

### macOS-Specific Issues

#### "python" vs "python3"

**Symptoms:**

```
python: command not found
```

**Solution:**

Use `python3` explicitly:

```bash
python3 --version
python3 -m pip install ...
```

Or create alias:

```bash
echo "alias python=python3" >> ~/.zshrc
echo "alias pip=pip3" >> ~/.zshrc
source ~/.zshrc
```

#### Xcode Command Line Tools

**Symptoms:**

```
xcrun: error: invalid active developer path
```

**Solution:**

```bash
xcode-select --install
```

#### Apple Silicon (M1/M2) Issues

**Symptoms:**

Compilation errors with native extensions.

**Solution:**

Use Rosetta or install ARM-compatible packages:

```bash
# Install Homebrew for ARM
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install ARM Python
brew install python@3.11

# Use this Python for installation
/opt/homebrew/bin/python3 -m venv .venv
```

---

## Getting Help

### Using Verbose Mode

Enable detailed logging to diagnose issues:

```bash
mcp-transcript input.mp3 --verbose
```

This shows:
- Device information (CPU/GPU)
- Model loading progress
- Processing steps
- Detailed error traces

### Log Files

MCP Transcript doesn't create automatic log files, but you can save output:

```bash
# Windows (Command Prompt)
mcp-transcript input.mp3 --verbose > log.txt 2>&1

# Windows (PowerShell)
mcp-transcript input.mp3 --verbose *> log.txt

# Linux/macOS
mcp-transcript input.mp3 --verbose &> log.txt
```

### System Information Command

Collect diagnostic information:

```bash
mcp-transcript info
```

Example output:

```
Python: 3.11.5
FFmpeg: Available (version 6.0)
CUDA: Not available (CPU mode)
HuggingFace Token: Set
```

### Reporting Issues

When reporting bugs, include:

1. **Command used:**
   ```bash
   mcp-transcript input.mp3 --model base --language en
   ```

2. **Error message:**
   Copy the full error output

3. **System information:**
   ```bash
   mcp-transcript info
   python --version
   ffmpeg -version
   ```

4. **Platform:**
   - OS: Windows 11 / Ubuntu 22.04 / macOS 13
   - Python: 3.11.5
   - Installation method: install.bat / install.sh

5. **Steps to reproduce:**
   Describe what you did step-by-step

6. **Expected vs actual behavior:**
   What should happen vs what actually happened

### Community Support

- **GitHub Issues:** [github.com/yourrepo/mcp-transcript/issues](https://github.com/yourrepo/mcp-transcript/issues)
- **Documentation:** [docs folder](../docs/)
- **Stack Overflow:** Tag questions with `mcp-transcript`

### Quick Diagnostics Checklist

Run through this checklist before reporting issues:

- [ ] Python 3.10+ installed: `python --version`
- [ ] FFmpeg installed: `ffmpeg -version`
- [ ] Virtual environment activated: Check prompt shows `(.venv)`
- [ ] Dependencies installed: `pip list | grep faster-whisper`
- [ ] Audio file is readable: `ffmpeg -i input.mp3`
- [ ] Sufficient disk space: At least 5 GB free
- [ ] HuggingFace token set (if using diarization): `mcp-transcript info`
- [ ] Tried with smaller model: `--model tiny`
- [ ] Tried without diarization: `--no-diarize`

---

## Common Error Messages Reference

| Error | Quick Fix |
|-------|-----------|
| `Python not found` | Install Python 3.10+ from python.org |
| `FFmpeg not found` | Install FFmpeg, add to PATH |
| `Failed to create virtual environment` | Install `python3-venv` (Linux) |
| `HuggingFace token required` | Set `HF_TOKEN` environment variable |
| `CUDA out of memory` | Use smaller model or `--device cpu` |
| `Audio file could not be decoded` | Verify FFmpeg installed, try converting to WAV |
| `Model not found` | Clear cache, retry with `--model base` |
| `Permission denied` | Don't use sudo, install in user directory |
| `Import Error: No module named...` | Activate virtual environment, reinstall dependencies |

---

## Still Having Issues?

If this guide didn't resolve your problem:

1. **Search existing issues:** Check if others have experienced this problem
2. **Try verbose mode:** Run with `--verbose` to get more information
3. **Simplify:** Try the simplest possible command first
4. **Isolate:** Test with a different audio file, model, or settings
5. **Update:** Ensure you have the latest version
6. **Report:** Create a detailed issue report with all diagnostic information

Remember: Most issues are related to environment setup (Python, FFmpeg, CUDA) rather than the application itself. Double-check your installation first!
