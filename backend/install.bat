@echo off
cd /d %~dp0

if not exist .venv (
    python -m venv .venv
)

call .venv\Scripts\activate

python -m pip install --upgrade pip setuptools wheel

python -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu

python -m pip install "git+https://github.com/openai/whisper.git" --no-build-isolation

python -m pip install fastapi==0.115.6 "uvicorn[standard]==0.34.0" python-multipart==0.0.20 pydantic-settings==2.7.0 httpx==0.28.1

echo.
echo Dependencies installed. Start server with:
echo   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
