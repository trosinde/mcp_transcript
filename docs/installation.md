# Installation Guide

This guide provides detailed instructions for installing MCP Transcript on Windows, Linux, and macOS.

## Table of Contents

- [System Requirements](#system-requirements)
- [Quick Installation](#quick-installation)
- [Step-by-Step Installation](#step-by-step-installation)
- [HuggingFace Token Setup](#huggingface-token-setup)
- [Verifying Installation](#verifying-installation)
- [Offline Installation](#offline-installation)
- [Upgrading](#upgrading)
- [Uninstallation](#uninstallation)
- [Common Installation Issues](#common-installation-issues)

---

## System Requirements

### Minimum Requirements

| Component | Requirement |
|-----------|-------------|
| **Python** | 3.10 or higher |
| **RAM** | 8 GB (16 GB recommended) |
| **Disk Space** | 5-10 GB (for models and dependencies) |
| **OS** | Windows 10/11, Ubuntu 20.04+, macOS 12+ |

### Required Software

#### Python 3.10+

Download from [python.org](https://www.python.org/downloads/):

- **Windows**: Download installer and check "Add Python to PATH"
- **Linux**: `sudo apt install python3.10 python3.10-venv python3-pip`
- **macOS**: `brew install python@3.10` or download from python.org

#### FFmpeg

FFmpeg is required for audio format conversion. The installation script will attempt to install it automatically.

**Manual Installation:**

| Platform | Command |
|----------|---------|
| **Windows** | `winget install ffmpeg` or `choco install ffmpeg` |
| **Ubuntu/Debian** | `sudo apt install ffmpeg` |
| **Fedora/RHEL** | `sudo dnf install ffmpeg` |
| **Arch Linux** | `sudo pacman -S ffmpeg` |
| **macOS** | `brew install ffmpeg` |

---

## Quick Installation

### Windows

```batch
git clone https://github.com/your-repo/mcp_transcript.git
cd mcp_transcript
install.bat
```

### Linux/macOS

```bash
git clone https://github.com/your-repo/mcp_transcript.git
cd mcp_transcript
chmod +x install.sh
./install.sh
```

The installation script will:
1. Check Python version (3.10+)
2. Install FFmpeg if not present
3. Create a virtual environment
4. Install all dependencies
5. Create launcher scripts

---

## Step-by-Step Installation

### Windows Manual Installation

```batch
:: 1. Clone the repository
git clone https://github.com/your-repo/mcp_transcript.git
cd mcp_transcript

:: 2. Create virtual environment
python -m venv .venv

:: 3. Activate virtual environment
.venv\Scripts\activate

:: 4. Upgrade pip
python -m pip install --upgrade pip

:: 5. Install dependencies
pip install -r requirements.txt

:: 6. Install package in editable mode
pip install -e .

:: 7. Verify installation
python -m mcp_transcript --version
```

### Linux/macOS Manual Installation

```bash
# 1. Clone the repository
git clone https://github.com/your-repo/mcp_transcript.git
cd mcp_transcript

# 2. Create virtual environment
python3 -m venv .venv

# 3. Activate virtual environment
source .venv/bin/activate

# 4. Upgrade pip
pip install --upgrade pip

# 5. Install dependencies
pip install -r requirements.txt

# 6. Install package in editable mode
pip install -e .

# 7. Verify installation
python -m mcp_transcript --version
```

---

## HuggingFace Token Setup

Speaker diarization requires a HuggingFace account and token.

### Step 1: Create HuggingFace Account

1. Go to [huggingface.co](https://huggingface.co/)
2. Click "Sign Up" and create an account
3. Verify your email address

### Step 2: Accept Model Terms

You must accept the terms for the diarization models:

1. Visit [pyannote/speaker-diarization-3.1](https://huggingface.co/pyannote/speaker-diarization-3.1)
2. Click "Agree and access repository"
3. Visit [pyannote/segmentation-3.0](https://huggingface.co/pyannote/segmentation-3.0)
4. Click "Agree and access repository"

### Step 3: Create Access Token

1. Go to [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
2. Click "New token"
3. Name it (e.g., "mcp-transcript")
4. Select "Read" access
5. Click "Generate token"
6. Copy the token

### Step 4: Set Environment Variable

**Windows (Command Prompt):**
```batch
setx HF_TOKEN "hf_your_token_here"
```

**Windows (PowerShell):**
```powershell
[Environment]::SetEnvironmentVariable("HF_TOKEN", "hf_your_token_here", "User")
```

**Linux/macOS:**
```bash
echo 'export HF_TOKEN="hf_your_token_here"' >> ~/.bashrc
source ~/.bashrc
```

**Or create a `.env` file in the project directory:**
```
HF_TOKEN=hf_your_token_here
```

---

## Google Cloud API Setup (Optional)

If you want to use the Google Speech-to-Text engine instead of local Whisper:

### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Cloud Speech-to-Text API

### Step 2: Create API Key

1. Go to [APIs & Services > Credentials](https://console.cloud.google.com/apis/credentials)
2. Click "Create Credentials" > "API Key"
3. Copy the generated API key
4. (Recommended) Restrict the key to Cloud Speech-to-Text API only

### Step 3: Set API Key

**Windows (Command Prompt):**
```batch
setx GOOGLE_API_KEY "your_api_key_here"
```

**Windows (PowerShell):**
```powershell
[Environment]::SetEnvironmentVariable("GOOGLE_API_KEY", "your_api_key_here", "User")
```

**Linux/macOS:**
```bash
echo 'export GOOGLE_API_KEY="your_api_key_here"' >> ~/.bashrc
source ~/.bashrc
```

**Or add to `.env` file:**
```
GOOGLE_API_KEY=your_api_key_here
MCP_TRANSCRIPT_ENGINE=google
```

**Important:** Never commit your `.env` file or share your API keys. The `.env` file is already in `.gitignore`.

---

## Verifying Installation

Run the info command to verify your installation:

```bash
python -m mcp_transcript info
```

Expected output:
```
+----------------------------------------------+
| MCP Transcript v0.1.0                        |
| Audio transcription with speaker diarization |
+----------------------------------------------+

Python: 3.11.5
FFmpeg: Available (ffmpeg version 6.0)
CUDA: Available (NVIDIA GeForce RTX 3080)
HuggingFace Token: Set
```

### Check Each Component

| Component | Expected Status |
|-----------|-----------------|
| Python | Version 3.10+ |
| FFmpeg | Available |
| CUDA | Available (optional, for GPU) |
| HuggingFace Token | Set (required for diarization) |

---

## Offline Installation

### Pre-download Dependencies

On a machine with internet access:

```bash
# Create a directory for packages
mkdir offline_packages
cd offline_packages

# Download all packages
pip download -r ../requirements.txt
```

### Install Offline

Copy the `offline_packages` directory to the target machine:

```bash
pip install --no-index --find-links=offline_packages -r requirements.txt
pip install -e .
```

### Pre-download Models

Models are downloaded on first use. To pre-download:

```python
# Download Whisper model
from faster_whisper import WhisperModel
model = WhisperModel("base")  # Downloads ~150MB

# Download diarization model (requires HF_TOKEN)
from pyannote.audio import Pipeline
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-3.1",
    use_auth_token="your_token"
)
```

---

## Upgrading

### From Git

```bash
cd mcp_transcript
git pull
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -e .
```

### Reinstall

```bash
# Remove old virtual environment
rm -rf .venv  # or rmdir /s /q .venv on Windows

# Run installation script again
./install.sh  # or install.bat on Windows
```

---

## Uninstallation

### Using Uninstall Scripts

**Windows:**
```batch
uninstall.bat
```

**Linux/macOS:**
```bash
./uninstall.sh
```

### Manual Uninstallation

```bash
# Remove virtual environment
rm -rf .venv

# Remove launcher scripts
rm -f mcp-transcript mcp-transcript.bat

# Remove model cache (optional)
rm -rf ~/.cache/huggingface
rm -rf ~/.cache/torch
```

---

## Common Installation Issues

### Python Not Found

**Windows:**
- Reinstall Python with "Add Python to PATH" checked
- Or manually add to PATH: `C:\Users\<user>\AppData\Local\Programs\Python\Python311\`

**Linux:**
```bash
sudo apt install python3.10 python3.10-venv
sudo update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.10 1
```

### FFmpeg Not Found

The installation script attempts automatic installation. If it fails:

**Windows:**
```batch
winget install ffmpeg
:: Or download from https://www.gyan.dev/ffmpeg/builds/
```

**Linux:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

### Permission Denied

**Linux/macOS:**
```bash
chmod +x install.sh
./install.sh
```

**Windows:** Run Command Prompt as Administrator

### Virtual Environment Creation Fails

```bash
# Install venv module
python3 -m pip install --user virtualenv

# Or on Ubuntu
sudo apt install python3.10-venv
```

### Dependency Installation Fails

**Network/Proxy Issues:**
```bash
pip install -r requirements.txt --proxy http://proxy:port
```

**PyTorch Installation Issues:**
Visit [pytorch.org](https://pytorch.org/get-started/locally/) for platform-specific instructions.

### Model Download Fails

```bash
# Clear HuggingFace cache
rm -rf ~/.cache/huggingface

# Set token and retry
export HF_TOKEN=your_token
python -m mcp_transcript info
```

---

## Next Steps

After successful installation:

1. Read the [Usage Guide](usage.md) for command examples
2. Configure settings in [Configuration Guide](configuration.md)
3. Check [Troubleshooting Guide](troubleshooting.md) if you encounter issues
