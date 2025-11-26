#!/usr/bin/env bash
# Uninstall script for MCP Transcript (Linux/macOS)
# This script removes the virtual environment and launcher script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get the script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${SCRIPT_DIR}/.venv"
LAUNCHER="${SCRIPT_DIR}/mcp-transcript"

echo "========================================"
echo "MCP Transcript Uninstaller (Linux/macOS)"
echo "========================================"
echo

echo "The following will be removed:"
echo

# Check what exists
ITEMS_TO_REMOVE=0

if [ -d "$VENV_DIR" ]; then
    echo -e "${GREEN}[X]${NC} Virtual environment: $VENV_DIR"
    ITEMS_TO_REMOVE=1
else
    echo -e "${YELLOW}[ ]${NC} Virtual environment: $VENV_DIR (not found)"
fi

if [ -f "$LAUNCHER" ]; then
    echo -e "${GREEN}[X]${NC} Launcher script: $LAUNCHER"
    ITEMS_TO_REMOVE=1
else
    echo -e "${YELLOW}[ ]${NC} Launcher script: $LAUNCHER (not found)"
fi

echo

# Check if there's anything to remove
if [ "$ITEMS_TO_REMOVE" -eq 0 ]; then
    echo "No files to remove. MCP Transcript appears to be already uninstalled."
    echo
    exit 0
fi

# Confirm with user
read -p "Do you want to proceed? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo
    echo "Uninstall cancelled."
    echo
    exit 0
fi

echo
echo "Uninstalling..."
echo

ERROR=0

# Remove virtual environment
if [ -d "$VENV_DIR" ]; then
    echo "Removing virtual environment..."
    if rm -rf "$VENV_DIR"; then
        echo -e "${GREEN}[OK]${NC} Virtual environment removed"
    else
        echo -e "${RED}WARNING:${NC} Failed to remove $VENV_DIR"
        ERROR=1
    fi
fi

# Remove launcher script
if [ -f "$LAUNCHER" ]; then
    echo "Removing launcher script..."
    if rm -f "$LAUNCHER"; then
        echo -e "${GREEN}[OK]${NC} Launcher script removed"
    else
        echo -e "${RED}WARNING:${NC} Failed to remove $LAUNCHER"
        ERROR=1
    fi
fi

echo

if [ "$ERROR" -eq 1 ]; then
    echo "========================================"
    echo -e "${YELLOW}Uninstall completed with warnings${NC}"
    echo "========================================"
    echo "Some files could not be removed."
    echo "Please check the warnings above and remove them manually."
else
    echo "========================================"
    echo -e "${GREEN}Uninstall completed successfully${NC}"
    echo "========================================"
    echo "MCP Transcript has been uninstalled."
    echo
    echo "Note: Source files in src/ and configuration files remain."
    echo "You can safely delete the entire directory if desired."
fi

echo
