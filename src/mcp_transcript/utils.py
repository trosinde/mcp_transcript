"""Utility functions for MCP Transcript."""

import subprocess
import sys
from pathlib import Path
from typing import Optional

from rich.console import Console

console = Console()


def format_timestamp(seconds: float) -> str:
    """Convert seconds to HH:MM:SS format."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def format_duration(seconds: float) -> str:
    """Format duration for display."""
    if seconds < 60:
        return f"{seconds:.1f} seconds"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f} minutes"
    else:
        hours = seconds / 3600
        return f"{hours:.1f} hours"


def check_ffmpeg() -> bool:
    """Check if FFmpeg is available in PATH."""
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return result.returncode == 0
    except (subprocess.SubprocessError, FileNotFoundError):
        return False


def get_ffmpeg_version() -> Optional[str]:
    """Get FFmpeg version string."""
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            first_line = result.stdout.split("\n")[0]
            return first_line
        return None
    except (subprocess.SubprocessError, FileNotFoundError):
        return None


def check_python_version() -> bool:
    """Check if Python version meets requirements (3.10+)."""
    return sys.version_info >= (3, 10)


def get_device_info() -> dict:
    """Get information about available compute devices."""
    info = {
        "cpu": True,
        "cuda": False,
        "cuda_device_count": 0,
        "cuda_device_name": None,
    }

    try:
        import torch

        info["cuda"] = torch.cuda.is_available()
        if info["cuda"]:
            info["cuda_device_count"] = torch.cuda.device_count()
            info["cuda_device_name"] = torch.cuda.get_device_name(0)
    except ImportError:
        pass

    return info


def validate_audio_file(file_path: Path, supported_formats: tuple) -> tuple[bool, str]:
    """
    Validate that an audio file exists and has a supported format.

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not file_path.exists():
        return False, f"File not found: {file_path}"

    if not file_path.is_file():
        return False, f"Not a file: {file_path}"

    suffix = file_path.suffix.lower()
    if suffix not in supported_formats:
        formats = ", ".join(supported_formats)
        return False, f"Unsupported format '{suffix}'. Supported: {formats}"

    # Check file is not empty
    if file_path.stat().st_size == 0:
        return False, f"File is empty: {file_path}"

    return True, ""


def ensure_output_dir(output_path: Path) -> None:
    """Ensure the output directory exists."""
    output_dir = output_path.parent
    if output_dir and not output_dir.exists():
        output_dir.mkdir(parents=True, exist_ok=True)
