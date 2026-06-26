/**
 * Whisper 转写服务 Node.js 客户端
 *
 * 用法:
 *   node src/transcribe.js ./video.mp4
 *   node src/transcribe.js ./video.mp4 --language zh
 *   node src/transcribe.js --url https://example.com/video.mp4
 */

import fs from "fs";
import path from "path";
import FormData from "form-data";
import fetch from "node-fetch";

const API_BASE = process.env.WHISPER_API_URL || "http://localhost:8000";

function parseArgs(argv) {
  const args = { file: null, url: null, language: null };
  for (let i = 2; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === "--language" || arg === "-l") {
      args.language = argv[++i];
    } else if (arg === "--url" || arg === "-u") {
      args.url = argv[++i];
    } else if (!arg.startsWith("-")) {
      args.file = arg;
    }
  }
  return args;
}

async function checkHealth() {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) {
    throw new Error(`Health check failed: ${res.status}`);
  }
  const data = await res.json();
  console.log("Service status:", data);
  if (!data.ffmpeg_available) {
    console.warn("Warning: FFmpeg is not available on the server.");
  }
  return data;
}

async function transcribeFile(filePath, language) {
  const absolutePath = path.resolve(filePath);
  if (!fs.existsSync(absolutePath)) {
    throw new Error(`File not found: ${absolutePath}`);
  }

  const form = new FormData();
  form.append("file", fs.createReadStream(absolutePath), path.basename(absolutePath));
  if (language) {
    form.append("language", language);
  }

  console.log(`Uploading ${absolutePath} ...`);

  const res = await fetch(`${API_BASE}/transcribe`, {
    method: "POST",
    body: form,
    headers: form.getHeaders(),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `Request failed: ${res.status}`);
  }

  return res.json();
}

async function transcribeUrl(url, language) {
  const form = new FormData();
  form.append("url", url);
  if (language) {
    form.append("language", language);
  }

  console.log(`Transcribing URL: ${url} ...`);

  const res = await fetch(`${API_BASE}/transcribe/url`, {
    method: "POST",
    body: form,
    headers: form.getHeaders(),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `Request failed: ${res.status}`);
  }

  return res.json();
}

function printResult(result) {
  console.log("\n=== Transcription Result ===");
  console.log("Language:", result.language ?? "auto");
  if (result.duration) {
    console.log("Duration:", `${result.duration.toFixed(1)}s`);
  }
  console.log("\n--- Full Text ---");
  console.log(result.text);

  if (result.segments?.length) {
    console.log("\n--- Segments ---");
    for (const seg of result.segments) {
      const start = formatTime(seg.start);
      const end = formatTime(seg.end);
      console.log(`[${start} -> ${end}] ${seg.text}`);
    }
  }
}

function formatTime(seconds) {
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

async function main() {
  const args = parseArgs(process.argv);

  if (!args.file && !args.url) {
    console.log(`
Whisper Transcription Client

Usage:
  npm run transcribe -- <video-file> [--language zh]
  npm run transcribe -- --url <media-url> [--language zh]

Environment:
  WHISPER_API_URL  API base URL (default: http://localhost:8000)
`);
    process.exit(1);
  }

  try {
    await checkHealth();

    const result = args.url
      ? await transcribeUrl(args.url, args.language)
      : await transcribeFile(args.file, args.language);

    printResult(result);
  } catch (err) {
    console.error("Error:", err.message);
    process.exit(1);
  }
}

main();
