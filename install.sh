#!/bin/bash

# ============================================================================
# MCP Transcript - Complete Linux/macOS Installation Script
# ============================================================================
# This script installs ALL required components including:
#   - Python 3.11 (if not installed)
#   - FFmpeg (if not installed)
#   - Virtual environment and dependencies
#   - MCP Transcript package
#
# The script detects existing installations and skips those steps.
# ============================================================================

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo -e "${BLUE}============================================================================${NC}"
echo -e "${BLUE} MCP Transcript - Complete Installation${NC}"
echo -e "${BLUE}============================================================================${NC}"
echo ""
echo "This script will install all required components:"
echo "  - Python 3.11 (if needed)"
echo "  - FFmpeg (if needed)"
echo "  - MCP Transcript and dependencies"
echo ""

# Detect OS
detect_os() {
    if [[ "$OSTYPE" == "darwin"* ]]; then
        echo "macos"
    elif [[ -f /etc/debian_version ]]; then
        echo "debian"
    elif [[ -f /etc/redhat-release ]]; then
        echo "redhat"
    elif [[ -f /etc/arch-release ]]; then
        echo "arch"
    else
        echo "unknown"
    fi
}

OS_TYPE=$(detect_os)
echo -e "${BLUE}Detected OS:${NC} $OS_TYPE"
echo ""

# ----------------------------------------------------------------------------
# [1/10] Check and Install Python
# ----------------------------------------------------------------------------
echo -e "${BLUE}[1/10]${NC} Checking Python installation..."

PYTHON_CMD=""
PYTHON_VERSION_OK=0

# IMPORTANT: Prefer standard Python over Anaconda/Miniconda
# Anaconda Python causes DLL/library conflicts with ML packages like ctranslate2

# Function to check if Python is from Anaconda
is_anaconda() {
    local python_path="$1"
    if $python_path -c "import sys; exit(0 if 'anaconda' in sys.version.lower() or 'conda' in sys.executable.lower() else 1)" 2>/dev/null; then
        return 0  # Is Anaconda
    fi
    return 1  # Not Anaconda
}

# First, try specific python versions (3.11, 3.12, 3.10) to find standard Python
for PY_VER in python3.11 python3.12 python3.10; do
    if command -v $PY_VER &> /dev/null; then
        PYTHON_VERSION=$($PY_VER --version 2>&1 | awk '{print $2}')
        echo "        Found $PY_VER: $PYTHON_VERSION"

        if ! is_anaconda "$PY_VER"; then
            PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
            PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

            if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 10 ] && [ "$PYTHON_MINOR" -le 12 ]; then
                PYTHON_VERSION_OK=1
                PYTHON_CMD="$PY_VER"
                echo -e "${GREEN}[OK] Standard Python $PYTHON_VERSION meets requirements (3.10-3.12)${NC}"
                break
            fi
        else
            echo -e "${YELLOW}        Skipping $PY_VER (Anaconda detected)${NC}"
        fi
    fi
done

# If no specific version found, check generic python3
if [ -z "$PYTHON_CMD" ]; then
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
        PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
        PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

        echo "        Found Python $PYTHON_VERSION"

        # Check if it's Anaconda
        if is_anaconda "python3"; then
            echo ""
            echo -e "${YELLOW}[WARNING] ============================================================${NC}"
            echo -e "${YELLOW}[WARNING] Detected Anaconda/Miniconda Python!${NC}"
            echo -e "${YELLOW}[WARNING] Anaconda can cause library conflicts with ML packages.${NC}"
            echo -e "${YELLOW}[WARNING] ============================================================${NC}"
            echo ""
            echo -e "${BLUE}[INFO]${NC} Recommended: Install standard Python from python.org"
            echo "        macOS:         brew install python@3.11"
            echo "        Ubuntu/Debian: sudo apt install python3.11 python3.11-venv"
            echo "        Fedora/RHEL:   sudo dnf install python3.11"
            echo ""
            read -p "Continue with Anaconda anyway? (y/N): " USE_ANACONDA
            if [[ ! "$USE_ANACONDA" =~ ^[Yy]$ ]]; then
                echo ""
                echo "Installation cancelled. Please install standard Python and try again."
                exit 1
            fi
            echo -e "${YELLOW}[WARNING] Proceeding with Anaconda - some features may not work correctly${NC}"
        fi

        if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 10 ]; then
            if [ "$PYTHON_MINOR" -le 12 ]; then
                PYTHON_VERSION_OK=1
                PYTHON_CMD="python3"
                echo -e "${GREEN}[OK] Python $PYTHON_VERSION meets requirements (3.10-3.12)${NC}"
            else
                echo -e "${YELLOW}[WARNING] Python $PYTHON_VERSION is too new - packages may not have wheels${NC}"
                echo -e "${BLUE}[INFO]${NC} Recommended: Python 3.10, 3.11, or 3.12"
            fi
        fi
    fi
fi

if [ "$PYTHON_VERSION_OK" -eq 0 ]; then
    echo -e "${YELLOW}[INFO] Python 3.10+ not found. Attempting automatic installation...${NC}"
    echo ""

    PYTHON_INSTALLED=0

    case "$OS_TYPE" in
        "macos")
            if command -v brew &> /dev/null; then
                echo "Installing Python 3.11 using Homebrew..."
                brew install python@3.11
                if [ $? -eq 0 ]; then
                    PYTHON_INSTALLED=1
                    PYTHON_CMD="python3.11"
                    echo -e "${GREEN}[OK] Python installed successfully via Homebrew${NC}"
                fi
            else
                echo -e "${YELLOW}Homebrew not found. Installing Homebrew first...${NC}"
                /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
                if command -v brew &> /dev/null; then
                    brew install python@3.11
                    if [ $? -eq 0 ]; then
                        PYTHON_INSTALLED=1
                        PYTHON_CMD="python3.11"
                        echo -e "${GREEN}[OK] Python installed successfully via Homebrew${NC}"
                    fi
                fi
            fi
            ;;
        "debian")
            echo "Installing Python 3.11 using apt..."
            sudo apt-get update
            sudo apt-get install -y python3.11 python3.11-venv python3-pip
            if [ $? -eq 0 ]; then
                PYTHON_INSTALLED=1
                PYTHON_CMD="python3.11"
                echo -e "${GREEN}[OK] Python installed successfully via apt${NC}"
            fi
            ;;
        "redhat")
            echo "Installing Python 3.11 using dnf/yum..."
            if command -v dnf &> /dev/null; then
                sudo dnf install -y python3.11 python3.11-pip
            else
                sudo yum install -y python3.11 python3.11-pip
            fi
            if [ $? -eq 0 ]; then
                PYTHON_INSTALLED=1
                PYTHON_CMD="python3.11"
                echo -e "${GREEN}[OK] Python installed successfully${NC}"
            fi
            ;;
        "arch")
            echo "Installing Python using pacman..."
            sudo pacman -S --noconfirm python python-pip
            if [ $? -eq 0 ]; then
                PYTHON_INSTALLED=1
                PYTHON_CMD="python3"
                echo -e "${GREEN}[OK] Python installed successfully via pacman${NC}"
            fi
            ;;
    esac

    if [ "$PYTHON_INSTALLED" -eq 0 ]; then
        echo ""
        echo -e "${RED}[ERROR] Automatic Python installation failed.${NC}"
        echo ""
        echo "Please install Python 3.10+ manually:"
        echo "  - macOS:         brew install python@3.11"
        echo "  - Ubuntu/Debian: sudo apt install python3.11 python3.11-venv"
        echo "  - Fedora/RHEL:   sudo dnf install python3.11"
        echo "  - Arch Linux:    sudo pacman -S python"
        echo "  - Or download from: https://www.python.org/downloads/"
        echo ""
        exit 1
    fi
fi

# Verify Python command works
if ! command -v $PYTHON_CMD &> /dev/null; then
    # Fallback to python3
    PYTHON_CMD="python3"
fi
echo ""

# ----------------------------------------------------------------------------
# [2/10] Check and Install FFmpeg
# ----------------------------------------------------------------------------
echo -e "${BLUE}[2/10]${NC} Checking FFmpeg installation..."

if command -v ffmpeg &> /dev/null; then
    FFMPEG_VERSION=$(ffmpeg -version 2>&1 | head -n 1)
    echo -e "${GREEN}[OK] FFmpeg already installed - skipping${NC}"
    echo "        $FFMPEG_VERSION"
else
    echo -e "${YELLOW}[INFO] FFmpeg not found. Attempting automatic installation...${NC}"
    echo ""

    FFMPEG_INSTALLED=0

    case "$OS_TYPE" in
        "macos")
            if command -v brew &> /dev/null; then
                echo "Installing FFmpeg using Homebrew..."
                brew install ffmpeg
                if [ $? -eq 0 ]; then
                    FFMPEG_INSTALLED=1
                    echo -e "${GREEN}[OK] FFmpeg installed successfully via Homebrew${NC}"
                fi
            fi
            ;;
        "debian")
            echo "Installing FFmpeg using apt..."
            sudo apt-get update
            sudo apt-get install -y ffmpeg
            if [ $? -eq 0 ]; then
                FFMPEG_INSTALLED=1
                echo -e "${GREEN}[OK] FFmpeg installed successfully via apt${NC}"
            fi
            ;;
        "redhat")
            echo "Installing FFmpeg using dnf/yum..."
            if command -v dnf &> /dev/null; then
                sudo dnf install -y ffmpeg
            else
                sudo yum install -y ffmpeg
            fi
            if [ $? -eq 0 ]; then
                FFMPEG_INSTALLED=1
                echo -e "${GREEN}[OK] FFmpeg installed successfully${NC}"
            fi
            ;;
        "arch")
            echo "Installing FFmpeg using pacman..."
            sudo pacman -S --noconfirm ffmpeg
            if [ $? -eq 0 ]; then
                FFMPEG_INSTALLED=1
                echo -e "${GREEN}[OK] FFmpeg installed successfully via pacman${NC}"
            fi
            ;;
    esac

    if [ "$FFMPEG_INSTALLED" -eq 0 ]; then
        echo ""
        echo -e "${YELLOW}[WARNING] Automatic FFmpeg installation failed.${NC}"
        echo ""
        echo "Please install FFmpeg manually:"
        echo "  - macOS:         brew install ffmpeg"
        echo "  - Ubuntu/Debian: sudo apt install ffmpeg"
        echo "  - Fedora/RHEL:   sudo dnf install ffmpeg"
        echo "  - Arch Linux:    sudo pacman -S ffmpeg"
        echo ""
        read -p "Continue without FFmpeg? (y/N): " CONTINUE
        if [[ ! "$CONTINUE" =~ ^[Yy]$ ]]; then
            echo "Installation cancelled. Please install FFmpeg and try again."
            exit 1
        fi
    fi
fi
echo ""

# ----------------------------------------------------------------------------
# [3/10] Check for existing virtual environment
# ----------------------------------------------------------------------------
echo -e "${BLUE}[3/10]${NC} Checking for existing virtual environment..."

if [ -d ".venv" ]; then
    echo -e "${YELLOW}[INFO] Virtual environment already exists.${NC}"
    read -p "Recreate virtual environment? (y/N): " RECREATE
    if [[ "$RECREATE" =~ ^[Yy]$ ]]; then
        echo "[INFO] Removing old virtual environment..."
        rm -rf .venv
        echo -e "${GREEN}[OK] Old virtual environment removed${NC}"
    else
        echo -e "${GREEN}[OK] Keeping existing virtual environment${NC}"
        SKIP_VENV_CREATE=1
    fi
fi
echo ""

# ----------------------------------------------------------------------------
# [4/10] Create Virtual Environment
# ----------------------------------------------------------------------------
if [ -z "$SKIP_VENV_CREATE" ]; then
    echo -e "${BLUE}[4/10]${NC} Creating virtual environment in .venv..."

    $PYTHON_CMD -m venv .venv
    if [ $? -ne 0 ]; then
        echo -e "${RED}[ERROR] Failed to create virtual environment.${NC}"
        echo ""
        echo "Make sure you have the venv module installed:"
        echo "  - Ubuntu/Debian: sudo apt install python3.11-venv"
        exit 1
    fi

    echo -e "${GREEN}[OK] Virtual environment created successfully${NC}"
else
    echo -e "${BLUE}[4/10]${NC} Skipping virtual environment creation..."
fi
echo ""

# ----------------------------------------------------------------------------
# [5/10] Activate Virtual Environment
# ----------------------------------------------------------------------------
echo -e "${BLUE}[5/10]${NC} Activating virtual environment..."

source .venv/bin/activate
if [ $? -ne 0 ]; then
    echo -e "${RED}[ERROR] Failed to activate virtual environment.${NC}"
    exit 1
fi

echo -e "${GREEN}[OK] Virtual environment activated${NC}"
echo ""

# ----------------------------------------------------------------------------
# [6/10] Upgrade pip and setuptools
# ----------------------------------------------------------------------------
echo -e "${BLUE}[6/10]${NC} Upgrading pip and setuptools..."

python -m pip install --upgrade pip setuptools wheel --quiet
if [ $? -ne 0 ]; then
    echo -e "${RED}[ERROR] Failed to upgrade pip.${NC}"
    exit 1
fi

echo -e "${GREEN}[OK] pip and setuptools upgraded successfully${NC}"
echo ""

# ----------------------------------------------------------------------------
# [7/10] Install Dependencies
# ----------------------------------------------------------------------------
echo -e "${BLUE}[7/10]${NC} Installing dependencies from requirements.txt..."
echo "        This may take several minutes (downloading PyTorch, etc.)..."
echo ""

if [ ! -f "requirements.txt" ]; then
    echo -e "${RED}[ERROR] requirements.txt not found.${NC}"
    echo "Please ensure you're running this script from the project root directory."
    exit 1
fi

pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo -e "${RED}[ERROR] Failed to install dependencies.${NC}"
    echo ""
    echo "If you encounter issues with PyTorch, visit:"
    echo "  https://pytorch.org/get-started/locally/"
    exit 1
fi

echo -e "${GREEN}[OK] Dependencies installed successfully${NC}"
echo ""

# ----------------------------------------------------------------------------
# [8/10] Install Package in Editable Mode
# ----------------------------------------------------------------------------
echo -e "${BLUE}[8/10]${NC} Installing mcp-transcript package..."

pip install -e .
if [ $? -ne 0 ]; then
    echo -e "${RED}[ERROR] Failed to install mcp-transcript package.${NC}"
    exit 1
fi

echo -e "${GREEN}[OK] Package installed successfully${NC}"
echo ""

# ----------------------------------------------------------------------------
# [9/10] Create Launcher Script
# ----------------------------------------------------------------------------
echo -e "${BLUE}[9/10]${NC} Creating launcher script..."

LAUNCHER_SCRIPT="mcp-transcript"

cat > "$LAUNCHER_SCRIPT" << 'EOF'
#!/bin/bash
# MCP Transcript Launcher Script
# Auto-activates virtual environment and runs mcp-transcript

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

if [ -f "$SCRIPT_DIR/.venv/bin/activate" ]; then
    source "$SCRIPT_DIR/.venv/bin/activate"
else
    echo "Error: Virtual environment not found at $SCRIPT_DIR/.venv"
    echo "Please run install.sh first"
    exit 1
fi

python -m mcp_transcript "$@"
EOF

chmod +x "$LAUNCHER_SCRIPT"
echo -e "${GREEN}[OK] Launcher script created: ./mcp-transcript${NC}"
echo ""

# ----------------------------------------------------------------------------
# [10/10] Verify Installation
# ----------------------------------------------------------------------------
echo -e "${BLUE}[10/10]${NC} Verifying installation..."

if python -m mcp_transcript --version &> /dev/null; then
    VERSION=$(python -m mcp_transcript --version 2>&1)
    echo "$VERSION"
    echo -e "${GREEN}[OK] Installation verified successfully${NC}"
else
    echo -e "${YELLOW}[WARNING] Version check failed, but installation may still work.${NC}"
fi
echo ""

# ----------------------------------------------------------------------------
# Success Message
# ----------------------------------------------------------------------------
echo -e "${GREEN}============================================================================${NC}"
echo -e "${GREEN} Installation Complete!${NC}"
echo -e "${GREEN}============================================================================${NC}"
echo ""
echo "All components have been installed:"
echo -e "  ${GREEN}[X]${NC} Python $($PYTHON_CMD --version 2>&1 | awk '{print $2}')"
if command -v ffmpeg &> /dev/null; then
    echo -e "  ${GREEN}[X]${NC} FFmpeg"
else
    echo -e "  ${YELLOW}[ ]${NC} FFmpeg (not installed - some features may be limited)"
fi
echo -e "  ${GREEN}[X]${NC} Virtual environment (.venv)"
echo -e "  ${GREEN}[X]${NC} MCP Transcript package"
echo ""
echo -e "${BLUE}USAGE:${NC}"
echo "  ./mcp-transcript transcribe audio.mp3"
echo "  ./mcp-transcript transcribe audio.mp3 -o transcript.md"
echo "  ./mcp-transcript --help"
echo ""
echo -e "${BLUE}NEXT STEPS:${NC}"
echo "  1. Set your HuggingFace token for speaker diarization:"
echo "     export HF_TOKEN=\"hf_your_token_here\""
echo "     # Add to ~/.bashrc or ~/.zshrc to make permanent"
echo ""
echo "  2. Get a token at: https://huggingface.co/settings/tokens"
echo ""
echo "  3. Accept model terms at:"
echo "     https://huggingface.co/pyannote/speaker-diarization-3.1"
echo ""
echo -e "${BLUE}DOCUMENTATION:${NC}"
echo "  See README.md and docs/ folder for detailed documentation"
echo ""
echo -e "${GREEN}============================================================================${NC}"
echo ""

# Deactivate virtual environment
deactivate
