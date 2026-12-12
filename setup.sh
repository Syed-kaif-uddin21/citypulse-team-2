#!/usr/bin/env bash
set -e

echo "Initializing City Pulse project structure..."

mkdir -p data scripts reports

if [ ! -d ".venv" ]; then
    python -m venv .venv
    echo "Virtual environment created at .venv"
fi

source .venv/Scripts/activate

python -m pip install --upgrade pip
pip install -r requirements.txt

echo "Setup complete!"
echo "Activate environment with: source .venv/Scripts/activate"
