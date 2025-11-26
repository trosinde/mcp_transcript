"""Command-line interface for MCP Transcript."""

import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn

from mcp_transcript import __version__
from mcp_transcript.config import Config, TranscriptionConfig, DiarizationConfig, OutputConfig
from mcp_transcript.audio import AudioProcessor
from mcp_transcript.transcriber import Transcriber
from mcp_transcript.diarizer import Diarizer, create_diarization_result_without_diarization
from mcp_transcript.markdown import MarkdownGenerator, MarkdownOptions
from mcp_transcript.utils import check_ffmpeg, get_device_info, validate_audio_file

console = Console()


def print_banner() -> None:
    """Print application banner."""
    console.print(
        Panel.fit(
            f"[bold blue]MCP Transcript[/bold blue] v{__version__}\n"
            "[dim]Audio transcription with speaker diarization[/dim]",
            border_style="blue",
        )
    )


def print_error(message: str) -> None:
    """Print error message."""
    console.print(f"[bold red]Error:[/bold red] {message}")


def print_success(message: str) -> None:
    """Print success message."""
    console.print(f"[bold green]Success:[/bold green] {message}")


def print_warning(message: str) -> None:
    """Print warning message."""
    console.print(f"[bold yellow]Warning:[/bold yellow] {message}")


@click.group(invoke_without_command=True)
@click.option("--version", "-v", is_flag=True, help="Show version and exit")
@click.pass_context
def main(ctx: click.Context, version: bool) -> None:
    """MCP Transcript - Audio transcription with speaker diarization."""
    if version:
        console.print(f"mcp-transcript version {__version__}")
        sys.exit(0)

    if ctx.invoked_subcommand is None:
        console.print(ctx.get_help())


@main.command()
@click.argument("input_file", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--output", "-o",
    type=click.Path(path_type=Path),
    help="Output markdown file path (default: input_file.md)"
)
@click.option(
    "--engine", "-e",
    type=click.Choice(["whisper", "google"]),
    default=None,
    help="Transcription engine: whisper (local) or google (cloud API)"
)
@click.option(
    "--model", "-m",
    type=click.Choice(["tiny", "base", "small", "medium", "large-v2", "large-v3"]),
    default="base",
    help="Whisper model size (default: base, only for whisper engine)"
)
@click.option(
    "--google-api-key",
    type=str,
    default=None,
    envvar="GOOGLE_API_KEY",
    help="Google Cloud API key (only for google engine)"
)
@click.option(
    "--language", "-l",
    type=str,
    default=None,
    help="Audio language (auto-detect if not specified)"
)
@click.option(
    "--no-diarize",
    is_flag=True,
    help="Disable speaker diarization"
)
@click.option(
    "--min-speakers",
    type=int,
    default=None,
    help="Minimum number of speakers expected"
)
@click.option(
    "--max-speakers",
    type=int,
    default=None,
    help="Maximum number of speakers expected"
)
@click.option(
    "--no-timestamps",
    is_flag=True,
    help="Exclude timestamps from output"
)
@click.option(
    "--device",
    type=click.Choice(["auto", "cpu", "cuda"]),
    default="auto",
    help="Compute device (default: auto, only for whisper engine)"
)
@click.option(
    "--hf-token",
    type=str,
    default=None,
    envvar="HF_TOKEN",
    help="HuggingFace token for diarization models"
)
@click.option(
    "--verbose", "-V",
    is_flag=True,
    help="Verbose output"
)
def transcribe(
    input_file: Path,
    output: Optional[Path],
    engine: Optional[str],
    model: str,
    google_api_key: Optional[str],
    language: Optional[str],
    no_diarize: bool,
    min_speakers: Optional[int],
    max_speakers: Optional[int],
    no_timestamps: bool,
    device: str,
    hf_token: Optional[str],
    verbose: bool,
) -> None:
    """Transcribe an audio file to markdown."""
    print_banner()

    # Validate input
    config = Config.load()
    is_valid, error = validate_audio_file(input_file, config.supported_formats)
    if not is_valid:
        print_error(error)
        sys.exit(1)

    # Check FFmpeg
    if not check_ffmpeg():
        print_error(
            "FFmpeg not found. Please install FFmpeg and ensure it's in your PATH.\n"
            "Download from: https://ffmpeg.org/download.html"
        )
        sys.exit(1)

    # Set output path
    if output is None:
        output = input_file.with_suffix(".md")

    # Determine engine (CLI > env > default)
    selected_engine = engine or config.transcription.engine

    # Validate Google API key if using google engine
    api_key = google_api_key or config.transcription.google_api_key
    if selected_engine == "google" and not api_key:
        print_error(
            "Google API key required for google engine.\n"
            "Set GOOGLE_API_KEY in .env file or use --google-api-key option."
        )
        sys.exit(1)

    # Configure
    config.transcription = TranscriptionConfig(
        engine=selected_engine,
        model_size=model,
        device=device,
        language=language,
        google_api_key=api_key,
    )
    config.diarization = DiarizationConfig(
        enabled=not no_diarize,
        min_speakers=min_speakers,
        max_speakers=max_speakers,
        huggingface_token=hf_token,
    )
    config.output = OutputConfig(
        include_timestamps=not no_timestamps,
    )

    if verbose:
        console.print(f"\n[dim]Engine: {selected_engine}[/dim]")
        if selected_engine == "whisper":
            device_info = get_device_info()
            console.print(f"[dim]Device: {device}[/dim]")
            if device_info["cuda"]:
                console.print(f"[dim]GPU: {device_info['cuda_device_name']}[/dim]")
            console.print(f"[dim]Model: {model}[/dim]")
        else:
            console.print(f"[dim]Using Google Cloud Speech-to-Text API[/dim]")
        console.print(f"[dim]Diarization: {'disabled' if no_diarize else 'enabled'}[/dim]")
        console.print()

    # Process
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            # Load and preprocess audio
            task = progress.add_task("[cyan]Loading audio...", total=None)
            with AudioProcessor(config.supported_formats) as audio_proc:
                audio_info = audio_proc.get_info(input_file)
                console.print(f"\n[dim]Duration: {audio_info.duration_formatted}[/dim]")
                console.print(f"[dim]Format: {audio_info.format}[/dim]")
                console.print()

                # Convert to WAV for processing
                wav_path = audio_proc.convert_to_wav(input_file)
                progress.remove_task(task)

                # Transcribe using selected engine
                if selected_engine == "google":
                    from mcp_transcript.google_transcriber import GoogleTranscriber
                    with GoogleTranscriber(config.transcription) as transcriber:
                        transcript = transcriber.transcribe(wav_path, progress)
                else:
                    with Transcriber(config.transcription) as transcriber:
                        transcript = transcriber.transcribe(wav_path, progress)

                # Diarize
                if config.diarization.enabled:
                    try:
                        with Diarizer(config.diarization) as diarizer:
                            speaker_segments = diarizer.diarize(wav_path, progress)
                            result = diarizer.align_transcript_with_speakers(
                                transcript,
                                speaker_segments,
                                config.output.speaker_labels,
                            )
                    except RuntimeError as e:
                        if "token" in str(e).lower():
                            print_warning(
                                "Diarization skipped: HuggingFace token not provided.\n"
                                "Use --hf-token or set HF_TOKEN environment variable."
                            )
                            result = create_diarization_result_without_diarization(transcript)
                        else:
                            raise
                else:
                    result = create_diarization_result_without_diarization(transcript)

                # Generate markdown
                task = progress.add_task("[cyan]Generating markdown...", total=None)
                generator = MarkdownGenerator(config.output)
                options = MarkdownOptions(
                    include_timestamps=config.output.include_timestamps,
                )
                generator.write(result, input_file, output, options)
                progress.remove_task(task)

        # Summary
        console.print()
        print_success(f"Transcript saved to: {output}")
        console.print(f"[dim]Detected {len(result.speakers)} speaker(s): {', '.join(result.speakers)}[/dim]")
        console.print(f"[dim]Language: {result.language}[/dim]")

    except Exception as e:
        print_error(str(e))
        if verbose:
            console.print_exception()
        sys.exit(1)


@main.command()
def info() -> None:
    """Show system information and check dependencies."""
    print_banner()
    console.print()

    # Python version
    console.print(f"[bold]Python:[/bold] {sys.version}")

    # FFmpeg
    if check_ffmpeg():
        from mcp_transcript.utils import get_ffmpeg_version
        ffmpeg_ver = get_ffmpeg_version()
        console.print(f"[bold]FFmpeg:[/bold] [green]Available[/green]")
        if ffmpeg_ver:
            console.print(f"  [dim]{ffmpeg_ver}[/dim]")
    else:
        console.print(f"[bold]FFmpeg:[/bold] [red]Not found[/red]")

    # GPU
    device_info = get_device_info()
    if device_info["cuda"]:
        console.print(f"[bold]CUDA:[/bold] [green]Available[/green]")
        console.print(f"  [dim]Devices: {device_info['cuda_device_count']}[/dim]")
        console.print(f"  [dim]GPU: {device_info['cuda_device_name']}[/dim]")
    else:
        console.print(f"[bold]CUDA:[/bold] [yellow]Not available (CPU mode)[/yellow]")

    # HuggingFace token
    import os
    hf_token = os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACE_TOKEN")
    if hf_token:
        console.print(f"[bold]HuggingFace Token:[/bold] [green]Set[/green]")
    else:
        console.print(f"[bold]HuggingFace Token:[/bold] [yellow]Not set (diarization may fail)[/yellow]")

    # Google API key
    google_api_key = os.getenv("GOOGLE_API_KEY")
    if google_api_key:
        console.print(f"[bold]Google API Key:[/bold] [green]Set[/green]")
    else:
        console.print(f"[bold]Google API Key:[/bold] [dim]Not set (google engine unavailable)[/dim]")

    # Default engine
    engine = os.getenv("MCP_TRANSCRIPT_ENGINE", "whisper")
    console.print(f"[bold]Default Engine:[/bold] {engine}")

    console.print()


@main.command()
@click.argument("input_files", nargs=-1, type=click.Path(exists=True, path_type=Path))
@click.option(
    "--output-dir", "-d",
    type=click.Path(path_type=Path),
    default=None,
    help="Output directory (default: same as input files)"
)
@click.option(
    "--engine", "-e",
    type=click.Choice(["whisper", "google"]),
    default=None,
    help="Transcription engine: whisper (local) or google (cloud API)"
)
@click.option(
    "--model", "-m",
    type=click.Choice(["tiny", "base", "small", "medium", "large-v2", "large-v3"]),
    default="base",
    help="Whisper model size"
)
@click.option(
    "--no-diarize",
    is_flag=True,
    help="Disable speaker diarization"
)
def batch(
    input_files: tuple[Path, ...],
    output_dir: Optional[Path],
    engine: Optional[str],
    model: str,
    no_diarize: bool,
) -> None:
    """Batch transcribe multiple audio files."""
    print_banner()

    if not input_files:
        print_error("No input files specified")
        sys.exit(1)

    console.print(f"\n[bold]Processing {len(input_files)} file(s)...[/bold]\n")

    success_count = 0
    for i, input_file in enumerate(input_files, 1):
        console.print(f"[{i}/{len(input_files)}] {input_file.name}")

        # Determine output path
        if output_dir:
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / f"{input_file.stem}.md"
        else:
            output_path = input_file.with_suffix(".md")

        try:
            # Use click context to invoke transcribe command
            ctx = click.Context(transcribe)
            ctx.invoke(
                transcribe,
                input_file=input_file,
                output=output_path,
                engine=engine,
                model=model,
                google_api_key=None,
                language=None,
                no_diarize=no_diarize,
                min_speakers=None,
                max_speakers=None,
                no_timestamps=False,
                device="auto",
                hf_token=None,
                verbose=False,
            )
            success_count += 1
        except SystemExit:
            pass  # Continue with next file
        except Exception as e:
            print_error(f"Failed: {e}")

        console.print()

    console.print(f"\n[bold]Completed: {success_count}/{len(input_files)} files[/bold]")


if __name__ == "__main__":
    main()
