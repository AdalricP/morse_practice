#!/bin/zsh
# Activate local venv and run the app from this script's directory
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$SCRIPT_DIR/.venv"

if [ ! -d "$VENV_DIR" ]; then
	echo "Virtual environment not found at $VENV_DIR"
	echo "Creating one now..."
	python3 -m venv "$VENV_DIR" || exit 1
fi

source "$VENV_DIR/bin/activate"
python -m pip install --upgrade pip >/dev/null 2>&1
python -m pip install pygame >/dev/null 2>&1
python "$SCRIPT_DIR/main.py"
