@echo off
setlocal enabledelayedexpansion

:: ============================================================================
:: MCP Transcript - Complete Windows Installation Script
:: ============================================================================
:: This script installs ALL required components including:
::   - Python 3.11 (if not installed)
::   - FFmpeg (if not installed)
::   - Virtual environment and dependencies
::   - MCP Transcript package
::
:: The script detects existing installations and skips those steps.
:: ============================================================================

echo.
echo ============================================================================
echo  MCP Transcript - Complete Windows Installation
echo ============================================================================
echo.
echo This script will install all required components:
echo   - Python 3.11 (if needed)
echo   - FFmpeg (if needed)
echo   - MCP Transcript and dependencies
echo.

:: ----------------------------------------------------------------------------
:: [1/10] Check and Install Python
:: ----------------------------------------------------------------------------
echo [1/10] Checking Python installation...

set PYTHON_CMD=
set PYTHON_VERSION=
set PYTHON_VERSION_OK=0

:: IMPORTANT: Prefer standard Python (py launcher) over Anaconda
:: Anaconda Python causes DLL conflicts with ML libraries like ctranslate2

:: First, try py launcher with specific versions (3.11, 3.12, 3.10)
:: This ensures we get standard Python, not Anaconda
for %%V in (3.11 3.12 3.10) do (
    if not defined PYTHON_CMD (
        py -%%V --version >nul 2>&1
        if not errorlevel 1 (
            set PYTHON_CMD=py -%%V
            for /f "tokens=2" %%i in ('py -%%V --version 2^>^&1') do set PYTHON_VERSION=%%i
            echo        Found Python !PYTHON_VERSION! via py launcher

            :: Verify it's not Anaconda (check for "packaged by Anaconda" in version string)
            py -%%V -c "import sys; exit(1 if 'anaconda' in sys.version.lower() else 0)" 2>nul
            if not errorlevel 1 (
                set PYTHON_VERSION_OK=1
                echo [OK] Standard Python !PYTHON_VERSION! ^(via py -%%V^) - recommended
            ) else (
                echo [WARNING] py -%%V points to Anaconda, skipping...
                set PYTHON_CMD=
            )
        )
    )
)

:: If py launcher didn't find standard Python, check direct paths
if not defined PYTHON_CMD (
    :: Check common installation paths for standard Python
    for %%P in (
        "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
        "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
        "%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
        "%ProgramFiles%\Python311\python.exe"
        "%ProgramFiles%\Python312\python.exe"
        "%ProgramFiles%\Python310\python.exe"
    ) do (
        if not defined PYTHON_CMD (
            if exist %%P (
                set PYTHON_CMD=%%P
                for /f "tokens=2" %%i in ('%%P --version 2^>^&1') do set PYTHON_VERSION=%%i
                echo        Found Python !PYTHON_VERSION! at %%P
                set PYTHON_VERSION_OK=1
                echo [OK] Standard Python !PYTHON_VERSION! found
            )
        )
    )
)

:: Last resort: check generic 'python' command but warn if it's Anaconda
if not defined PYTHON_CMD (
    python --version >nul 2>&1
    if not errorlevel 1 (
        for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
        echo        Found Python !PYTHON_VERSION!

        :: Check if this is Anaconda
        python -c "import sys; exit(1 if 'anaconda' in sys.version.lower() else 0)" 2>nul
        if errorlevel 1 (
            echo.
            echo [WARNING] ============================================================
            echo [WARNING] Detected Anaconda Python!
            echo [WARNING] Anaconda causes DLL conflicts with ML libraries.
            echo [WARNING] ============================================================
            echo.
            echo [INFO] Recommended: Install standard Python from python.org
            echo        Run: winget install Python.Python.3.11
            echo        Then restart this script.
            echo.
            set /p USE_ANACONDA="Continue with Anaconda anyway? (y/N): "
            if /i not "!USE_ANACONDA!"=="y" (
                echo.
                echo Installation cancelled. Please install standard Python and try again.
                pause
                exit /b 1
            )
            echo [WARNING] Proceeding with Anaconda - some features may not work correctly
        )

        :: Extract major and minor version numbers
        for /f "tokens=1,2 delims=." %%a in ("!PYTHON_VERSION!") do (
            set PYTHON_MAJOR=%%a
            set PYTHON_MINOR=%%b
        )

        :: Check if Python version is 3.10 or higher
        if !PYTHON_MAJOR! GEQ 3 (
            if !PYTHON_MINOR! GEQ 10 (
                if !PYTHON_MINOR! LEQ 12 (
                    set PYTHON_CMD=python
                    set PYTHON_VERSION_OK=1
                    echo [OK] Python !PYTHON_VERSION! meets requirements ^(3.10-3.12^)
                ) else (
                    echo [WARNING] Python !PYTHON_VERSION! is too new - packages may not have wheels
                    echo [INFO] Recommended: Python 3.10, 3.11, or 3.12
                )
            )
        )
    )
)

:: If no suitable Python found, try to install
if !PYTHON_VERSION_OK! EQU 0 (
    echo [INFO] Suitable Python ^(3.10-3.12^) not found. Attempting automatic installation...
    echo.

    :: Try winget first (Windows 10/11)
    winget --version >nul 2>&1
    if not errorlevel 1 (
        echo [INFO] Installing Python 3.11 using winget...
        winget install --id Python.Python.3.11 -e --source winget --accept-package-agreements --accept-source-agreements
        if not errorlevel 1 (
            echo [OK] Python installed successfully via winget
            echo [INFO] Please restart this script in a NEW terminal window.
            echo        The PATH needs to be refreshed for Python to be available.
            pause
            exit /b 0
        )
        echo [WARNING] winget installation failed, trying alternative methods...
    )

    :: Try choco if available
    choco --version >nul 2>&1
    if not errorlevel 1 (
        echo [INFO] Installing Python 3.11 using Chocolatey...
        choco install python311 -y
        if not errorlevel 1 (
            echo [OK] Python installed successfully via Chocolatey
            echo [INFO] Please restart this script in a NEW terminal window.
            pause
            exit /b 0
        )
        echo [WARNING] Chocolatey installation failed...
    )

    :: Manual installation instructions
    echo.
    echo [ERROR] Automatic Python installation failed.
    echo.
    echo Please install Python manually:
    echo   1. Go to: https://www.python.org/downloads/
    echo   2. Download Python 3.11 ^(recommended^) or 3.12
    echo   3. Run the installer
    echo   4. IMPORTANT: Check "Add Python to PATH" during installation
    echo   5. Restart this script after installation
    echo.
    echo NOTE: Avoid using Anaconda Python - use standard python.org Python.
    echo.
    pause
    exit /b 1
)

echo        Using: !PYTHON_CMD!
echo.

:: ----------------------------------------------------------------------------
:: [2/10] Check and Install FFmpeg
:: ----------------------------------------------------------------------------
echo [2/10] Checking FFmpeg installation...

ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo [INFO] FFmpeg not found. Attempting automatic installation...
    echo.

    set FFMPEG_INSTALLED=0

    :: Try winget first (Windows 10/11)
    winget --version >nul 2>&1
    if not errorlevel 1 (
        echo [INFO] Installing FFmpeg using winget...
        winget install --id Gyan.FFmpeg -e --source winget --accept-package-agreements --accept-source-agreements
        if not errorlevel 1 (
            set FFMPEG_INSTALLED=1
            echo [OK] FFmpeg installed successfully via winget
            echo [INFO] You may need to restart your terminal for PATH changes.
        ) else (
            echo [WARNING] winget installation failed, trying alternatives...
        )
    )

    :: Try choco if winget failed
    if !FFMPEG_INSTALLED! EQU 0 (
        choco --version >nul 2>&1
        if not errorlevel 1 (
            echo [INFO] Installing FFmpeg using Chocolatey...
            choco install ffmpeg -y
            if not errorlevel 1 (
                set FFMPEG_INSTALLED=1
                echo [OK] FFmpeg installed successfully via Chocolatey
            ) else (
                echo [WARNING] Chocolatey installation failed...
            )
        )
    )

    :: If still not installed, provide manual instructions
    if !FFMPEG_INSTALLED! EQU 0 (
        echo.
        echo [WARNING] Automatic FFmpeg installation failed.
        echo.
        echo Please install FFmpeg manually:
        echo   Option 1: winget install ffmpeg
        echo   Option 2: choco install ffmpeg
        echo   Option 3: Download from https://www.gyan.dev/ffmpeg/builds/
        echo            - Download ffmpeg-release-essentials.zip
        echo            - Extract to C:\ffmpeg
        echo            - Add C:\ffmpeg\bin to your system PATH
        echo.
        set /p CONTINUE="Continue without FFmpeg? (y/N): "
        if /i not "!CONTINUE!"=="y" (
            echo Installation cancelled. Please install FFmpeg and try again.
            pause
            exit /b 1
        )
    )
) else (
    for /f "tokens=3" %%i in ('ffmpeg -version 2^>^&1 ^| findstr /C:"ffmpeg version"') do (
        echo [OK] FFmpeg %%i already installed - skipping
        goto :ffmpeg_done
    )
    echo [OK] FFmpeg already installed - skipping
)
:ffmpeg_done
echo.

:: ----------------------------------------------------------------------------
:: [3/10] Check for existing virtual environment
:: ----------------------------------------------------------------------------
echo [3/10] Checking for existing virtual environment...

if exist .venv (
    echo [INFO] Virtual environment already exists.
    set /p RECREATE="Recreate virtual environment? (y/N): "
    if /i "!RECREATE!"=="y" (
        echo [INFO] Removing old virtual environment...
        rd /s /q .venv
        if errorlevel 1 (
            echo [ERROR] Failed to remove old virtual environment.
            echo Please delete the .venv directory manually and try again.
            pause
            exit /b 1
        )
        echo [OK] Old virtual environment removed
    ) else (
        echo [OK] Keeping existing virtual environment
        goto :skip_venv_create
    )
)

:: ----------------------------------------------------------------------------
:: [4/10] Create Virtual Environment
:: ----------------------------------------------------------------------------
echo [4/10] Creating virtual environment in .venv...
echo        Using: !PYTHON_CMD!

!PYTHON_CMD! -m venv .venv
if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment.
    echo.
    echo Make sure you have the venv module installed.
    echo Try: !PYTHON_CMD! -m pip install --upgrade pip setuptools
    pause
    exit /b 1
)

echo [OK] Virtual environment created successfully
:skip_venv_create
echo.

:: ----------------------------------------------------------------------------
:: [5/10] Activate Virtual Environment
:: ----------------------------------------------------------------------------
echo [5/10] Activating virtual environment...

call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo [ERROR] Failed to activate virtual environment.
    pause
    exit /b 1
)

echo [OK] Virtual environment activated
echo.

:: ----------------------------------------------------------------------------
:: [6/10] Upgrade pip and setuptools
:: ----------------------------------------------------------------------------
echo [6/10] Upgrading pip and setuptools...

python -m pip install --upgrade pip setuptools wheel --quiet
if errorlevel 1 (
    echo [ERROR] Failed to upgrade pip.
    pause
    exit /b 1
)

echo [OK] pip and setuptools upgraded successfully
echo.

:: ----------------------------------------------------------------------------
:: [7/10] Install Dependencies
:: ----------------------------------------------------------------------------
echo [7/10] Installing dependencies from requirements.txt...
echo        This may take several minutes (downloading PyTorch, etc.)...
echo.

if not exist requirements.txt (
    echo [ERROR] requirements.txt not found.
    echo Please ensure you're running this script from the project root directory.
    pause
    exit /b 1
)

python -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    echo.
    echo If you encounter issues with PyTorch, try:
    echo   pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118
    echo.
    echo Or visit: https://pytorch.org/get-started/locally/
    pause
    exit /b 1
)

echo [OK] Dependencies installed successfully
echo.

:: ----------------------------------------------------------------------------
:: [8/10] Install Package in Editable Mode
:: ----------------------------------------------------------------------------
echo [8/10] Installing mcp-transcript package...

python -m pip install -e .
if errorlevel 1 (
    echo [ERROR] Failed to install mcp-transcript package.
    pause
    exit /b 1
)

echo [OK] Package installed successfully
echo.

:: ----------------------------------------------------------------------------
:: [9/10] Create Launcher Script
:: ----------------------------------------------------------------------------
echo [9/10] Creating launcher script...

set LAUNCHER_SCRIPT=%~dp0mcp-transcript.bat
(
    echo @echo off
    echo :: MCP Transcript Launcher Script
    echo :: Auto-activates virtual environment and runs mcp-transcript
    echo call "%~dp0.venv\Scripts\activate.bat"
    echo python -m mcp_transcript %%*
) > "%LAUNCHER_SCRIPT%"

if errorlevel 1 (
    echo [ERROR] Failed to create launcher script.
    pause
    exit /b 1
)

echo [OK] Launcher script created: mcp-transcript.bat
echo.

:: ----------------------------------------------------------------------------
:: [10/10] Verify Installation
:: ----------------------------------------------------------------------------
echo [10/10] Verifying installation...

python -m mcp_transcript --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Version check failed, trying info command...
    python -m mcp_transcript info
    if errorlevel 1 (
        echo [ERROR] Installation verification failed.
        pause
        exit /b 1
    )
) else (
    python -m mcp_transcript --version
    echo [OK] Installation verified successfully
)
echo.

:: ----------------------------------------------------------------------------
:: Success Message
:: ----------------------------------------------------------------------------
echo ============================================================================
echo  Installation Complete!
echo ============================================================================
echo.
echo All components have been installed:
echo   [X] Python %PYTHON_VERSION%
ffmpeg -version >nul 2>&1
if not errorlevel 1 (
    echo   [X] FFmpeg
) else (
    echo   [ ] FFmpeg (not installed - some features may be limited)
)
echo   [X] Virtual environment (.venv)
echo   [X] MCP Transcript package
echo.
echo USAGE:
echo   mcp-transcript.bat transcribe audio.mp3
echo   mcp-transcript.bat transcribe audio.mp3 -o transcript.md
echo   mcp-transcript.bat --help
echo.
echo NEXT STEPS:
echo   1. Set your HuggingFace token for speaker diarization:
echo      setx HF_TOKEN "hf_your_token_here"
echo.
echo   2. Get a token at: https://huggingface.co/settings/tokens
echo.
echo   3. Accept model terms at:
echo      https://huggingface.co/pyannote/speaker-diarization-3.1
echo.
echo DOCUMENTATION:
echo   See README.md and docs/ folder for detailed documentation
echo.
echo ============================================================================
echo.

endlocal
pause
exit /b 0
