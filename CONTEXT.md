# MCP Transcript - Project Context

## Project Overview

**Project Name:** MCP Transcript
**Type:** Python Console Application
**Purpose:** Audio transcription tool that converts audio files to markdown documents with speaker diarization (voice distinction)
**Supported Formats:** MP3, WAV, M4A, FLAC, OGG, WEBM

---

## Technical Constraints

### Application Type
- **Console Application:** Command-line interface only (no GUI)
- **Language:** Python 3.10+ (standard CPython distribution)
- **Isolation:** Must run in isolated virtual environment
- **Installation:** Complete automated installation script

### Environment Requirements

#### Prerequisites (User Must Have)
- Python 3.10 or higher installed (standard python.org distribution)
- pip (included with Python)
- Internet connection (for initial setup)
- FFmpeg installed and available in PATH

#### Isolation Strategy
The application MUST be installed in an isolated Python virtual environment to:
- Avoid conflicts with system Python packages
- Ensure reproducible installations
- Allow clean uninstallation
- Support multiple Python versions on same system

### Installation Script Requirements

#### IR-001: Automated Installation
- **IR-001.1:** The installation script SHALL create a dedicated virtual environment
- **IR-001.2:** The installation script SHALL install all Python dependencies automatically
- **IR-001.3:** The installation script SHALL verify Python version compatibility before proceeding
- **IR-001.4:** The installation script SHALL check for FFmpeg availability and provide guidance if missing
- **IR-001.5:** The installation script SHALL download required ML models during setup
- **IR-001.6:** The installation script SHALL create platform-appropriate launcher scripts

#### IR-002: Cross-Platform Installation
- **IR-002.1:** The installation SHALL provide `install.bat` for Windows
- **IR-002.2:** The installation SHALL provide `install.sh` for Linux/macOS
- **IR-002.3:** The installation scripts SHALL use only standard Python/OS utilities
- **IR-002.4:** The installation SHALL NOT require administrator/root privileges

#### IR-003: Installation Verification
- **IR-003.1:** The installation script SHALL run a verification test after setup
- **IR-003.2:** The installation script SHALL report success/failure clearly
- **IR-003.3:** The installation script SHALL log all actions for troubleshooting

### Project Structure

```
mcp_transcript/
├── install.bat                 # Windows installation script
├── install.sh                  # Linux/macOS installation script
├── uninstall.bat              # Windows uninstallation script
├── uninstall.sh               # Linux/macOS uninstallation script
├── requirements.txt           # Python dependencies (pinned versions)
├── setup.py                   # Package setup for pip install
├── pyproject.toml             # Modern Python project configuration
├── CONTEXT.md                 # This file
├── README.md                  # User-facing documentation
├── CHANGELOG.md               # Version history
├── LICENSE                    # License file
├── src/
│   └── mcp_transcript/
│       ├── __init__.py
│       ├── __main__.py        # Entry point: python -m mcp_transcript
│       ├── cli.py             # Command-line interface
│       ├── transcriber.py     # Core transcription logic
│       ├── diarizer.py        # Speaker diarization
│       ├── audio.py           # Audio file handling
│       ├── markdown.py        # Markdown output generation
│       ├── config.py          # Configuration management
│       └── utils.py           # Utility functions
├── tests/
│   ├── __init__.py
│   ├── conftest.py            # pytest fixtures
│   ├── test_cli.py
│   ├── test_transcriber.py
│   ├── test_diarizer.py
│   ├── test_audio.py
│   ├── test_markdown.py
│   └── test_data/             # Sample audio files for testing
├── docs/
│   ├── installation.md
│   ├── usage.md
│   ├── configuration.md
│   └── troubleshooting.md
└── .venv/                     # Virtual environment (created by install script)
```

### Launcher Scripts

After installation, the following launchers SHALL be created:

**Windows:**
- `mcp-transcript.bat` - Activates venv and runs the application

**Linux/macOS:**
- `mcp-transcript` - Shell script that activates venv and runs the application

### Usage After Installation

```bash
# Windows
mcp-transcript.bat input.mp3 -o output.md

# Linux/macOS
./mcp-transcript input.mp3 -o output.md

# Or via Python module (from activated venv)
python -m mcp_transcript input.mp3 -o output.md
```

---

## Requirements

### Functional Requirements

#### FR-001: Audio Input Processing
- **FR-001.1:** The system SHALL accept audio files in MP3, WAV, M4A, FLAC, OGG, and WEBM formats
- **FR-001.2:** The system SHALL validate audio file integrity before processing
- **FR-001.3:** The system SHALL support audio files up to 2 hours in duration
- **FR-001.4:** The system SHALL support mono and stereo audio channels

#### FR-002: Speech-to-Text Transcription
- **FR-002.1:** The system SHALL convert spoken audio to text with minimum 90% accuracy for clear speech
- **FR-002.2:** The system SHALL preserve punctuation and sentence structure
- **FR-002.3:** The system SHALL support multiple languages (configurable)
- **FR-002.4:** The system SHALL handle overlapping speech gracefully

#### FR-003: Speaker Diarization
- **FR-003.1:** The system SHALL distinguish between different speakers in the audio
- **FR-003.2:** The system SHALL assign consistent labels to each speaker throughout the transcript
- **FR-003.3:** The system SHALL support automatic speaker detection (unknown number of speakers)
- **FR-003.4:** The system SHALL allow manual specification of expected speaker count
- **FR-003.5:** The system SHALL allow custom speaker name mapping (e.g., Speaker 1 -> "John")

#### FR-004: Markdown Output
- **FR-004.1:** The system SHALL generate output in valid Markdown format
- **FR-004.2:** The system SHALL include metadata header (date, duration, speakers, source file)
- **FR-004.3:** The system SHALL format speaker changes with clear visual distinction
- **FR-004.4:** The system SHALL include timestamps at configurable intervals
- **FR-004.5:** The system SHALL support output filename customization

#### FR-005: Command Line Interface
- **FR-005.1:** The system SHALL provide a CLI for single file transcription
- **FR-005.2:** The system SHALL provide batch processing for multiple files
- **FR-005.3:** The system SHALL display progress indication during processing
- **FR-005.4:** The system SHALL provide meaningful error messages

### Non-Functional Requirements

#### NFR-001: Performance
- **NFR-001.1:** The system SHALL process audio at minimum 2x real-time speed on standard hardware
- **NFR-001.2:** The system SHALL support GPU acceleration when available
- **NFR-001.3:** The system SHALL use streaming processing to minimize memory footprint

#### NFR-002: Reliability
- **NFR-002.1:** The system SHALL handle corrupted audio files without crashing
- **NFR-002.2:** The system SHALL support resumable processing for long files
- **NFR-002.3:** The system SHALL log errors to a configurable log file

#### NFR-003: Usability
- **NFR-003.1:** The system SHALL provide sensible defaults for all optional parameters
- **NFR-003.2:** The system SHALL include comprehensive --help documentation
- **NFR-003.3:** The system SHALL provide verbose mode for debugging

#### NFR-004: Portability & Installation
- **NFR-004.1:** The system SHALL run on Windows, macOS, and Linux
- **NFR-004.2:** The system SHALL run in an isolated Python virtual environment
- **NFR-004.3:** The system SHALL provide automated installation scripts (install.bat/install.sh)
- **NFR-004.4:** The system SHALL NOT require administrator/root privileges for installation
- **NFR-004.5:** The system SHALL only depend on standard Python installation (python.org)
- **NFR-004.6:** The system SHALL provide clean uninstallation scripts

---

## Output Format Specification

### Markdown Structure

```markdown
---
title: Transcript - {filename}
date: {transcription_date}
source: {original_filename}
duration: {HH:MM:SS}
speakers: {speaker_count}
---

# Transcript: {filename}

**Duration:** {duration}
**Speakers:** {speaker_list}
**Generated:** {timestamp}

---

## Transcript

**[00:00:00] Speaker 1:**
Lorem ipsum dolor sit amet, consectetur adipiscing elit.

**[00:00:15] Speaker 2:**
Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.

**[00:00:32] Speaker 1:**
Ut enim ad minim veniam, quis nostrud exercitation.

---

## Summary

{optional_ai_generated_summary}
```

---

## Development Process

### Process Model: Agile with Documentation Gates and Parallel Execution

We follow an iterative agile process with mandatory documentation checkpoints and support for parallel task execution using specialized subagents.

### Sprint Structure (2-week sprints)

1. **Sprint Planning** - Requirements review, task breakdown, estimation, parallelization analysis
2. **Development** - Implementation with daily standups (parallel streams where applicable)
3. **Documentation Gate** - Technical docs must be updated before merge
4. **Review & Testing** - Code review, automated tests, manual QA
5. **Sprint Review** - Demo, stakeholder feedback
6. **Retrospective** - Process improvement

---

### Parallel Execution Model

#### Overview
To maximize development efficiency, independent tasks SHALL be executed in parallel using specialized subagents. Each subagent operates autonomously within its defined scope and reports results back to the orchestrating agent.

#### Parallelization Rules

| Rule | Description |
|------|-------------|
| **PR-001** | Tasks with no dependencies on each other SHALL be executed in parallel |
| **PR-002** | Maximum parallel execution limit: **4 concurrent subagents** |
| **PR-003** | Each subagent SHALL have a clearly defined scope and deliverable |
| **PR-004** | Subagents SHALL NOT modify files being worked on by other subagents |
| **PR-005** | Results from parallel tasks SHALL be integrated sequentially after completion |

#### Subagent Types

| Subagent Type | Purpose | Typical Tasks |
|---------------|---------|---------------|
| **Explore** | Codebase analysis and research | Find files, understand architecture, locate patterns |
| **Implement** | Code implementation | Write modules, functions, classes |
| **Test** | Test creation and execution | Unit tests, integration tests, test fixtures |
| **Document** | Documentation creation | API docs, user guides, inline comments |
| **Review** | Code quality analysis | Static analysis, best practices review |

#### Parallelization Patterns

**Pattern 1: Independent Module Development**
```
┌─────────────────────────────────────────────────────────────┐
│                    Orchestrator Agent                        │
├─────────────────────────────────────────────────────────────┤
│  Analyzes tasks, identifies parallel opportunities          │
└──────────┬──────────┬──────────┬──────────┬────────────────┘
           │          │          │          │
           ▼          ▼          ▼          ▼
    ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
    │ Subagent │ │ Subagent │ │ Subagent │ │ Subagent │
    │ Module A │ │ Module B │ │ Module C │ │ Module D │
    └──────────┘ └──────────┘ └──────────┘ └──────────┘
           │          │          │          │
           ▼          ▼          ▼          ▼
    ┌─────────────────────────────────────────────────────────┐
    │              Integration & Verification                  │
    └─────────────────────────────────────────────────────────┘
```

**Pattern 2: Development + Testing in Parallel**
```
┌───────────────────────────────────────┐
│          Orchestrator Agent           │
└──────────┬────────────────┬───────────┘
           │                │
           ▼                ▼
    ┌─────────────┐  ┌─────────────┐
    │ Implement   │  │ Test        │
    │ Subagent    │  │ Subagent    │
    │ (Feature X) │  │ (Feature Y) │
    └─────────────┘  └─────────────┘
```

**Pattern 3: Exploration Fan-Out**
```
┌───────────────────────────────────────────────────────────┐
│                   Orchestrator Agent                       │
│            "Find all error handling patterns"              │
└────┬──────────┬──────────┬──────────┬────────────────────┘
     │          │          │          │
     ▼          ▼          ▼          ▼
┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐
│ Explore │ │ Explore │ │ Explore │ │ Explore │
│ src/    │ │ tests/  │ │ lib/    │ │ utils/  │
└─────────┘ └─────────┘ └─────────┘ └─────────┘
     │          │          │          │
     └──────────┴──────────┴──────────┘
                    │
                    ▼
         ┌─────────────────────┐
         │ Consolidated Report │
         └─────────────────────┘
```

#### Task Decomposition for Parallelization

Before executing tasks, analyze and decompose into parallel streams:

```
1. Identify all tasks in the current work item
2. Build dependency graph
3. Group independent tasks (no shared file modifications)
4. Assign to subagents (max 4 parallel)
5. Execute parallel batch
6. Collect results
7. Integrate and verify
8. Repeat for next batch of tasks
```

#### Example: Implementing MCP Transcript Modules in Parallel

```
Sprint Task: Implement core modules

Dependency Analysis:
- audio.py      → depends on: config.py, utils.py
- transcriber.py → depends on: config.py
- diarizer.py   → depends on: config.py, transcriber.py
- markdown.py   → depends on: diarizer.py
- cli.py        → depends on: all modules

Parallel Execution Plan:

Batch 1 (parallel - no dependencies):
  ├── Subagent 1: config.py
  └── Subagent 2: utils.py

Batch 2 (parallel - depend only on Batch 1):
  ├── Subagent 1: audio.py
  └── Subagent 2: transcriber.py

Batch 3 (sequential - depends on transcriber.py):
  └── Subagent 1: diarizer.py

Batch 4 (sequential - depends on diarizer.py):
  └── Subagent 1: markdown.py

Batch 5 (sequential - depends on all):
  └── Subagent 1: cli.py

Batch 6 (parallel - independent of implementation):
  ├── Subagent 1: Unit tests for config, utils
  ├── Subagent 2: Unit tests for audio, transcriber
  ├── Subagent 3: Unit tests for diarizer, markdown
  └── Subagent 4: Integration tests for cli
```

#### Subagent Communication Protocol

| Phase | Action | Description |
|-------|--------|-------------|
| **Dispatch** | Orchestrator → Subagent | Clear task definition, scope, constraints |
| **Execution** | Subagent works autonomously | No inter-subagent communication |
| **Report** | Subagent → Orchestrator | Results, files modified, issues encountered |
| **Integration** | Orchestrator | Merge results, resolve conflicts, verify |

#### Conflict Resolution

When parallel subagents produce conflicting changes:

1. **File Conflicts**: Orchestrator manually integrates changes
2. **Design Conflicts**: Escalate to Tech Lead for decision
3. **Test Failures**: Re-run affected subagent with constraints

---

### Definition of Done

A feature is considered complete when:
- [ ] Code implemented and follows style guidelines
- [ ] Unit tests written with >80% coverage
- [ ] Integration tests pass
- [ ] Code review approved by at least one team member
- [ ] Technical documentation updated
- [ ] User documentation updated (if user-facing)
- [ ] No critical or high-severity bugs
- [ ] Performance benchmarks met
- [ ] Parallel execution constraints verified (no race conditions)

### Branching Strategy

- `main` - Production-ready code
- `develop` - Integration branch
- `feature/*` - Feature branches
- `bugfix/*` - Bug fix branches
- `release/*` - Release preparation branches

### Code Review Standards

- All changes require pull request
- Minimum 1 approval required
- CI pipeline must pass
- No unresolved comments
- Documentation reviewed alongside code
- Parallel execution patterns reviewed for correctness

---

## Team Structure & Roles

### Core Team

#### Product Owner
**Responsibilities:**
- Define and prioritize product backlog
- Clarify requirements with stakeholders
- Accept/reject completed work
- Make scope decisions

**Expectations:**
- Available for questions within 4 business hours
- Attend all sprint ceremonies
- Provide clear acceptance criteria

---

#### Requirements Engineer
**Responsibilities:**
- Elicit, analyze, and document requirements
- Maintain requirements traceability matrix
- Ensure requirements are testable and measurable
- Facilitate requirements workshops
- Manage requirements changes through change control

**Expectations:**
- Requirements documented in standardized format
- Impact analysis for all change requests
- Requirements reviews before sprint planning
- Maintain living documentation

**Deliverables:**
- Requirements specification document
- Use case diagrams
- Requirements traceability matrix
- Change request log

---

#### Software Architect / Tech Lead
**Responsibilities:**
- Define system architecture and design patterns
- Make technology stack decisions
- Ensure code quality and consistency
- Mentor developers
- Resolve technical blockers

**Expectations:**
- Architecture decision records (ADRs) for significant decisions
- Regular architecture reviews
- Code review participation
- Technical risk identification

**Deliverables:**
- Architecture design document
- Technology stack documentation
- ADRs
- API specifications

---

#### Software Developers (2-3)
**Responsibilities:**
- Implement features according to specifications
- Write unit and integration tests
- Participate in code reviews
- Update technical documentation
- Fix bugs and address technical debt

**Expectations:**
- Follow coding standards
- Test-driven development where applicable
- Daily progress updates
- Collaborative problem-solving

**Deliverables:**
- Working, tested code
- Code documentation (docstrings, comments)
- Unit test suites
- Technical notes

---

#### QA Engineer / Tester
**Responsibilities:**
- Design and execute test plans
- Perform manual and automated testing
- Report and track bugs
- Validate fixes
- Performance and load testing

**Expectations:**
- Test plans before development starts
- Bug reports with reproduction steps
- Regression testing for all releases
- Test automation maintenance

**Deliverables:**
- Test plan document
- Test cases and scripts
- Bug reports
- Test summary reports
- Automated test suites

---

#### Technical Writer
**Responsibilities:**
- Create and maintain user documentation
- Write API documentation
- Develop tutorials and guides
- Ensure documentation accuracy
- Review developer-written docs

**Expectations:**
- Documentation updated with each release
- Clear, consistent writing style
- User-focused content
- Documentation review participation

**Deliverables:**
- User guide / manual
- API reference documentation
- Installation guide
- Quick start guide
- FAQ and troubleshooting guide
- Release notes

---

### Extended Team (As Needed)

#### DevOps Engineer
- CI/CD pipeline maintenance
- Release automation
- Infrastructure management

#### UX Designer (If GUI Added)
- User interface design
- User experience research
- Accessibility compliance

---

## Quality Assurance Process

### Testing Levels

1. **Unit Testing**
   - Developer responsibility
   - Minimum 80% code coverage
   - Run on every commit

2. **Integration Testing**
   - Test component interactions
   - API contract testing
   - Run on pull requests

3. **System Testing**
   - End-to-end functionality
   - Cross-platform testing
   - Run before releases

4. **Acceptance Testing**
   - Requirements validation
   - Product owner sign-off
   - Run before releases

5. **Performance Testing**
   - Processing speed benchmarks
   - Memory usage profiling
   - Run on significant changes

### Test Data Requirements

- Sample audio files in all supported formats
- Multi-speaker conversation samples
- Various audio quality levels (clean, noisy, compressed)
- Different languages and accents
- Edge cases (silence, music, overlapping speech)

### Bug Severity Classification

| Severity | Description | Response Time |
|----------|-------------|---------------|
| Critical | System crash, data loss | Immediate |
| High | Major feature broken | Within 24 hours |
| Medium | Feature degraded | Within sprint |
| Low | Minor issue, workaround exists | Backlog |

---

## Documentation Standards

### Required Documentation

1. **Project Documentation**
   - README.md - Project overview, quick start
   - CONTRIBUTING.md - Contribution guidelines
   - CHANGELOG.md - Version history
   - LICENSE - License information

2. **Technical Documentation**
   - Architecture overview
   - API reference
   - Configuration guide
   - Deployment guide

3. **User Documentation**
   - Installation guide
   - User manual
   - CLI reference
   - Troubleshooting guide

### Documentation Format

- All documentation in Markdown
- Diagrams in Mermaid or PlantUML (source committed)
- Screenshots with alt text
- Version-controlled alongside code

### Documentation Review

- Technical accuracy review by developer
- Clarity review by technical writer
- Completeness check against requirements

---

## Technology Stack

### Runtime Environment

| Component | Specification |
|-----------|---------------|
| Python | 3.10+ (standard CPython from python.org) |
| Environment | Isolated virtual environment (venv) |
| Package Manager | pip (bundled with Python) |

### Core Dependencies

| Library | Purpose | Notes |
|---------|---------|-------|
| faster-whisper | Speech-to-text transcription | CTranslate2-based Whisper implementation |
| pyannote.audio | Speaker diarization | Requires HuggingFace token for models |
| pydub | Audio file handling | Requires FFmpeg |
| click | CLI framework | Lightweight, decorator-based |
| rich | Console output | Progress bars, formatted output |

### Development Dependencies

| Library | Purpose |
|---------|---------|
| pytest | Testing framework |
| pytest-cov | Coverage reporting |
| black | Code formatting |
| ruff | Linting |
| mypy | Type checking |

### External Requirements (Not Python)

| Tool | Purpose | Installation |
|------|---------|--------------|
| FFmpeg | Audio format conversion | User must install separately |
| CUDA toolkit | GPU acceleration (optional) | User must install separately |

### requirements.txt (Pinned Versions)

```
# Core dependencies
faster-whisper>=0.10.0
pyannote.audio>=3.1.0
pydub>=0.25.1
click>=8.1.0
rich>=13.0.0

# Audio processing
numpy>=1.24.0
torch>=2.0.0
torchaudio>=2.0.0

# Utilities
python-dotenv>=1.0.0
```

### Development Installation

```bash
# After running install script, for development:
.venv\Scripts\activate     # Windows
source .venv/bin/activate  # Linux/macOS

pip install -e ".[dev]"    # Install with dev dependencies
```

---

## Installation Script Specifications

### install.bat (Windows)

```batch
@echo off
setlocal enabledelayedexpansion

echo ============================================
echo MCP Transcript - Installation Script
echo ============================================
echo.

REM Step 1: Check Python version
echo [1/6] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10+ from https://python.org
    exit /b 1
)

for /f "tokens=2 delims= " %%v in ('python --version') do set PYTHON_VERSION=%%v
echo Found Python %PYTHON_VERSION%

REM Step 2: Check FFmpeg
echo [2/6] Checking FFmpeg installation...
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo WARNING: FFmpeg not found in PATH
    echo Please install FFmpeg from https://ffmpeg.org
    echo Installation will continue, but audio processing may fail
)

REM Step 3: Create virtual environment
echo [3/6] Creating virtual environment...
if exist .venv (
    echo Virtual environment already exists, recreating...
    rmdir /s /q .venv
)
python -m venv .venv
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    exit /b 1
)

REM Step 4: Activate and install dependencies
echo [4/6] Installing dependencies...
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    exit /b 1
)

REM Step 5: Install package in development mode
echo [5/6] Installing MCP Transcript...
pip install -e .
if errorlevel 1 (
    echo ERROR: Failed to install package
    exit /b 1
)

REM Step 6: Create launcher script
echo [6/6] Creating launcher script...
(
    echo @echo off
    echo call "%~dp0.venv\Scripts\activate.bat"
    echo python -m mcp_transcript %%*
) > mcp-transcript.bat

REM Verification
echo.
echo ============================================
echo Verifying installation...
echo ============================================
python -m mcp_transcript --version
if errorlevel 1 (
    echo ERROR: Installation verification failed
    exit /b 1
)

echo.
echo ============================================
echo Installation complete!
echo ============================================
echo.
echo Usage: mcp-transcript.bat input.mp3 -o output.md
echo Run 'mcp-transcript.bat --help' for more options
echo.

endlocal
```

### install.sh (Linux/macOS)

```bash
#!/bin/bash
set -e

echo "============================================"
echo "MCP Transcript - Installation Script"
echo "============================================"
echo

# Step 1: Check Python version
echo "[1/6] Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.10+ from https://python.org"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 10 ]); then
    echo "ERROR: Python 3.10+ required, found $PYTHON_VERSION"
    exit 1
fi
echo "Found Python $PYTHON_VERSION"

# Step 2: Check FFmpeg
echo "[2/6] Checking FFmpeg installation..."
if ! command -v ffmpeg &> /dev/null; then
    echo "WARNING: FFmpeg not found"
    echo "Please install FFmpeg: sudo apt install ffmpeg (Debian/Ubuntu)"
    echo "                       brew install ffmpeg (macOS)"
    echo "Installation will continue, but audio processing may fail"
fi

# Step 3: Create virtual environment
echo "[3/6] Creating virtual environment..."
if [ -d ".venv" ]; then
    echo "Virtual environment already exists, recreating..."
    rm -rf .venv
fi
python3 -m venv .venv

# Step 4: Activate and install dependencies
echo "[4/6] Installing dependencies..."
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Step 5: Install package in development mode
echo "[5/6] Installing MCP Transcript..."
pip install -e .

# Step 6: Create launcher script
echo "[6/6] Creating launcher script..."
cat > mcp-transcript << 'EOF'
#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/.venv/bin/activate"
python -m mcp_transcript "$@"
EOF
chmod +x mcp-transcript

# Verification
echo
echo "============================================"
echo "Verifying installation..."
echo "============================================"
python -m mcp_transcript --version

echo
echo "============================================"
echo "Installation complete!"
echo "============================================"
echo
echo "Usage: ./mcp-transcript input.mp3 -o output.md"
echo "Run './mcp-transcript --help' for more options"
echo
```

### Uninstallation Scripts

**uninstall.bat (Windows):**
```batch
@echo off
echo Removing MCP Transcript...
if exist .venv rmdir /s /q .venv
if exist mcp-transcript.bat del mcp-transcript.bat
echo Uninstallation complete.
```

**uninstall.sh (Linux/macOS):**
```bash
#!/bin/bash
echo "Removing MCP Transcript..."
rm -rf .venv
rm -f mcp-transcript
echo "Uninstallation complete."
```

---

## Risk Register

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Poor transcription accuracy | Medium | High | Multiple model options, confidence scoring |
| Speaker diarization errors | Medium | Medium | Allow manual correction, configurable sensitivity |
| Performance on long files | Medium | Medium | Streaming processing, progress indicators |
| Cross-platform compatibility | Low | Medium | CI testing on all platforms |
| Model download/setup complexity | Medium | Medium | Clear docs, offline mode option |
| Python version incompatibility | Medium | High | Version check in install script, clear error messages |
| FFmpeg not installed | High | High | Detection in install script, installation guidance |
| Virtual environment creation fails | Low | High | Fallback instructions, troubleshooting docs |
| Large dependency download fails | Medium | Medium | Retry logic, offline installation option |
| HuggingFace token required | High | Medium | Clear setup instructions, token validation |
| Disk space insufficient for models | Medium | Medium | Size estimation before download, model size options |

---

## Success Criteria

### MVP (Minimum Viable Product)

- [ ] **Installation**
  - [ ] install.bat works on Windows 10/11 with Python 3.10+
  - [ ] install.sh works on Ubuntu 22.04+ and macOS 12+
  - [ ] Virtual environment created successfully
  - [ ] All dependencies installed without errors
  - [ ] Launcher script created and functional

- [ ] **Core Functionality**
  - [ ] Transcribe MP3, WAV, M4A files
  - [ ] Basic speaker diarization (2-4 speakers)
  - [ ] Markdown output with timestamps
  - [ ] CLI with essential options (input, output, help, version)

- [ ] **Quality**
  - [ ] Installation completes in under 10 minutes (excluding model downloads)
  - [ ] Clear error messages for common failure scenarios
  - [ ] Uninstall script removes all created files

### Version 1.0

- [ ] **Installation Enhancements**
  - [ ] Offline installation support (pre-downloaded dependencies)
  - [ ] Installation logging for troubleshooting
  - [ ] Upgrade script for existing installations
  - [ ] Model download progress indication

- [ ] **Full Functionality**
  - [ ] All supported audio formats (MP3, WAV, M4A, FLAC, OGG, WEBM)
  - [ ] Robust speaker diarization (unlimited speakers)
  - [ ] Custom speaker naming
  - [ ] Batch processing
  - [ ] GPU acceleration (auto-detected)
  - [ ] Configuration file support

- [ ] **Documentation**
  - [ ] Complete installation guide
  - [ ] CLI reference documentation
  - [ ] Troubleshooting guide
  - [ ] Example outputs

- [ ] **Quality**
  - [ ] Cross-platform testing (Windows, Linux, macOS)
  - [ ] Unit test coverage >80%
  - [ ] Integration tests for installation scripts

### Future Considerations

- Real-time transcription
- Web interface
- Cloud processing option
- Translation capabilities
- Custom vocabulary support
- Integration APIs
- Docker containerization
- PyPI package distribution

---

## Communication

### Channels

- **Daily Standups:** Brief sync on progress and blockers
- **Sprint Ceremonies:** Planning, review, retrospective
- **Documentation:** Project wiki / docs folder
- **Issue Tracking:** GitHub Issues / Project board
- **Code Discussion:** Pull request comments

### Meeting Schedule

| Meeting | Frequency | Duration | Attendees |
|---------|-----------|----------|-----------|
| Daily Standup | Daily | 15 min | All |
| Sprint Planning | Bi-weekly | 2 hours | All |
| Sprint Review | Bi-weekly | 1 hour | All + stakeholders |
| Retrospective | Bi-weekly | 1 hour | Core team |
| Architecture Review | As needed | 1 hour | Tech lead + devs |

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2025-11-26 | Team | Initial context document |
| 1.1 | 2025-11-26 | Team | Added Python console application specifications, isolated virtual environment requirements, installation script specifications (install.bat/install.sh), project structure, technology stack details, and expanded success criteria |
| 1.2 | 2025-11-26 | Team | Added Parallel Execution Model with subagent support: parallelization rules (max 4 concurrent), subagent types (Explore, Implement, Test, Document, Review), execution patterns, task decomposition workflow, communication protocol, and conflict resolution |
