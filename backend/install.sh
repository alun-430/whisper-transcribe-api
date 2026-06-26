#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  python -m venv .venv
fi

source .venv/Scripts/activate 2>/dev/null || source .venv/bin/activate

python -m pip install --upgrade pip setuptools wheel

# PyTorch must be installed before whisper
python -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu

# Whisper from GitHub (PyPI 20240930 breaks on Python 3.13)
python -m pip install "git+https://github.com/openai/whisper.git" --no-build-isolation

python -m pip install fastapi==0.115.6 "uvicorn[standard]==0.34.0" python-multipart==0.0.20 pydantic-settings==2.7.0 httpx==0.28.1

echo ""
echo "Dependencies installed. Start server with:"
echo "  uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
