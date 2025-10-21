# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python-based boat weight calculator application. The project uses Python 3.13 and follows a simple structure with the main application logic in `main.py`.

## Development Setup

- Python version: 3.13 (specified in `.python-version`)
- Package manager: UV
- Project configuration: `pyproject.toml` using modern Python packaging standards
- No external dependencies currently specified

## Common Commands

### Package Management
```bash
uv add <package>          # Add a dependency
uv remove <package>       # Remove a dependency
uv sync                   # Install dependencies
```

### Running the Application
```bash
python main.py
```

### Project Structure
- `main.py`: Entry point and main application logic
- `pyproject.toml`: Project configuration and metadata
- `.python-version`: Specifies Python 3.13 requirement

## Architecture Notes

The application is currently a simple single-file Python script with a basic entry point. As the boat weight calculator functionality is developed, consider organizing code into appropriate modules for different aspects like:
- Weight calculation logic
- Boat type definitions
- User input handling
- Output formatting