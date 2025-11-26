@echo off
REM Uninstall script for MCP Transcript (Windows)
REM This script removes the virtual environment and launcher script

setlocal enabledelayedexpansion

echo ========================================
echo MCP Transcript Uninstaller (Windows)
echo ========================================
echo.

REM Get the script directory
set "SCRIPT_DIR=%~dp0"
set "VENV_DIR=%SCRIPT_DIR%.venv"
set "LAUNCHER=%SCRIPT_DIR%mcp-transcript.bat"

echo The following will be removed:
echo.

REM Check what exists
set "ITEMS_TO_REMOVE="

if exist "%VENV_DIR%" (
    echo [X] Virtual environment: %VENV_DIR%
    set "ITEMS_TO_REMOVE=1"
) else (
    echo [ ] Virtual environment: %VENV_DIR% (not found)
)

if exist "%LAUNCHER%" (
    echo [X] Launcher script: %LAUNCHER%
    set "ITEMS_TO_REMOVE=1"
) else (
    echo [ ] Launcher script: %LAUNCHER% (not found)
)

echo.

REM Check if there's anything to remove
if not defined ITEMS_TO_REMOVE (
    echo No files to remove. MCP Transcript appears to be already uninstalled.
    echo.
    pause
    exit /b 0
)

REM Confirm with user
set /p "CONFIRM=Do you want to proceed? (y/N): "
if /i not "%CONFIRM%"=="y" (
    echo.
    echo Uninstall cancelled.
    echo.
    pause
    exit /b 0
)

echo.
echo Uninstalling...
echo.

REM Remove virtual environment
if exist "%VENV_DIR%" (
    echo Removing virtual environment...
    rmdir /s /q "%VENV_DIR%"
    if exist "%VENV_DIR%" (
        echo WARNING: Failed to remove %VENV_DIR%
        set "ERROR=1"
    ) else (
        echo [OK] Virtual environment removed
    )
)

REM Remove launcher script
if exist "%LAUNCHER%" (
    echo Removing launcher script...
    del /f /q "%LAUNCHER%"
    if exist "%LAUNCHER%" (
        echo WARNING: Failed to remove %LAUNCHER%
        set "ERROR=1"
    ) else (
        echo [OK] Launcher script removed
    )
)

echo.
if defined ERROR (
    echo ========================================
    echo Uninstall completed with warnings
    echo ========================================
    echo Some files could not be removed.
    echo Please check the warnings above and remove them manually.
) else (
    echo ========================================
    echo Uninstall completed successfully
    echo ========================================
    echo MCP Transcript has been uninstalled.
    echo.
    echo Note: Source files in src/ and configuration files remain.
    echo You can safely delete the entire directory if desired.
)

echo.
pause
