# Whisper 视频/音频转文字服务

基于 **FastAPI + FFmpeg + OpenAI Whisper** 的语音转写 HTTP 服务，附带 **Node.js** 客户端示例。

上传视频或音频 → FFmpeg 提取音频 → Whisper 转写为文字，返回全文与时间戳分段。

## 功能特性

- 支持常见视频/音频格式（mp4、mkv、mp3、wav 等）
- REST API，自带 Swagger 交互文档
- 支持本地上传与 URL 远程下载
- 可选指定语言（如 `zh`）或自动识别
- 返回带时间戳的分段结果，便于做字幕
- Node.js CLI 与 SDK 示例

## 架构

```
客户端 (Swagger / curl / Node.js / Python)
        │
        ▼  POST /transcribe
┌─────────────────────────────────────────┐
│              FastAPI 后端                │
│  1. 接收并校验文件                        │
│  2. FFmpeg → 16kHz 单声道 WAV             │
│  3. OpenAI Whisper 转写                  │
│  4. 返回 text + segments                 │
└─────────────────────────────────────────┘
```

## 环境要求

| 依赖 | 版本 | 说明 |
|------|------|------|
| Python | 3.10+（3.13 可用） | 后端运行时 |
| FFmpeg | 任意近期版本 | 必须加入 PATH |
| Node.js | 18+ | 仅客户端需要 |
| Git | 可选 | 克隆与部署 |

### 安装 FFmpeg

```bash
# Windows
winget install Gyan.FFmpeg

# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg
```

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/YOUR_USERNAME/whisper-transcription.git
cd whisper-transcription
```

### 2. 安装并启动后端

```bash
cd backend

python -m venv .venv

# 激活虚拟环境
source .venv/Scripts/activate   # Windows: Git Bash / zsh
# .venv\Scripts\activate        # Windows: CMD
# .venv\Scripts\Activate.ps1    # Windows: PowerShell

# 一键安装依赖
./install.sh        # Git Bash / zsh / Linux / macOS
# install.bat       # Windows CMD

# 配置（可选）
cp .env.example .env

# 启动
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

服务启动后访问：

- API 文档：http://localhost:8000/docs
- 健康检查：http://localhost:8000/health

### 3. 转写第一个文件

**Swagger（推荐新手）**

1. 打开 http://localhost:8000/docs
2. 展开 `POST /transcribe` → **Try it out**
3. 选择视频/音频文件
4. `language` **留空**（自动识别）或填 `zh`
5. 点击 **Execute**

**curl**

```bash
curl -X POST http://localhost:8000/transcribe \
  -F "file=@/path/to/video.mp4" \
  -F "language=zh"
```

**Node.js 客户端**

```bash
cd client
npm install
npm run transcribe -- /path/to/video.mp4 --language zh
```

## API 概览

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/health` | 服务与 FFmpeg 状态 |
| POST | `/transcribe` | 上传文件转写 |
| POST | `/transcribe/url` | 从 URL 下载并转写 |

详细说明见 [docs/使用指南.md](docs/使用指南.md)。

## 配置

复制 `backend/.env.example` 为 `backend/.env`：

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `WHISPER_MODEL` | `base` | `tiny` / `base` / `small` / `medium` / `large` |
| `WHISPER_DEVICE` | `cpu` | `cpu` 或 `cuda`（需 NVIDIA GPU） |
| `WHISPER_LANGUAGE` | 空 | 默认语言，空则自动检测 |
| `MAX_UPLOAD_MB` | `2048` | 最大上传体积（MB） |
| `FFMPEG_PATH` | `ffmpeg` | FFmpeg 可执行文件路径 |

修改 `.env` 后需重启服务。

## 项目结构

```
whisper/
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── main.py          # 路由入口
│   │   ├── config.py        # 配置
│   │   ├── models/          # 请求/响应模型
│   │   └── services/
│   │       ├── audio_extractor.py   # FFmpeg
│   │       └── transcriber.py       # Whisper
│   ├── install.sh / install.bat
│   ├── requirements.txt
│   └── .env.example
├── client/                  # Node.js 客户端
│   └── src/
│       ├── index.js         # SDK
│       └── transcribe.js    # CLI
├── docs/
│   └── 使用指南.md
└── README.md
```

## Python 3.13 安装说明

PyPI 上的 `openai-whisper==20240930` 在 Python 3.13 下可能安装失败，请使用项目自带的安装脚本，或手动执行：

```bash
python -m pip install --upgrade pip setuptools wheel
python -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
python -m pip install "git+https://github.com/openai/whisper.git" --no-build-isolation
python -m pip install fastapi uvicorn python-multipart pydantic-settings httpx
```

若 GitHub 网络不稳定，可下载 [whisper 源码 zip](https://github.com/openai/whisper/archive/refs/heads/main.zip) 解压后执行 `pip install . --no-build-isolation`。

## 常见问题

| 错误 | 原因 | 处理 |
|------|------|------|
| `File too large` | 超过 `MAX_UPLOAD_MB` | 增大 `.env` 中 `MAX_UPLOAD_MB` 并重启 |
| `Unsupported language: string` | Swagger 中 language 填了占位符 `string` | 留空或填 `zh`/`en` 等 |
| `FFmpeg is not installed` | 未安装或未加入 PATH | 安装 FFmpeg 后重启终端 |
| Whisper 安装失败 | Python 3.13 兼容性 / 网络 | 见上方安装说明 |

更多问题见 [docs/使用指南.md](docs/使用指南.md#常见问题)。

## 许可证

MIT License — 见 [LICENSE](LICENSE)。

## 相关链接

- [OpenAI Whisper](https://github.com/openai/whisper)
- [FastAPI 文档](https://fastapi.tiangolo.com/)
- [FFmpeg 官网](https://ffmpeg.org/)
