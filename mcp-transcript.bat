@echo off
:: MCP Transcript Launcher Script
:: Auto-activates virtual environment and runs mcp-transcript
call "C:\Users\thors\source\repos\mcp_transcript\.venv\Scripts\activate.bat"
python -m mcp_transcript %*
