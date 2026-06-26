/**
 * 可复用的 Node.js SDK 模块
 */

import fs from "fs";
import path from "path";
import FormData from "form-data";
import fetch from "node-fetch";

export class WhisperClient {
  constructor(baseUrl = "http://localhost:8000") {
    this.baseUrl = baseUrl.replace(/\/$/, "");
  }

  async health() {
    const res = await fetch(`${this.baseUrl}/health`);
    if (!res.ok) throw new Error(`Health check failed: ${res.status}`);
    return res.json();
  }

  async transcribeFile(filePath, { language } = {}) {
    const form = new FormData();
    form.append("file", fs.createReadStream(path.resolve(filePath)), path.basename(filePath));
    if (language) form.append("language", language);

    const res = await fetch(`${this.baseUrl}/transcribe`, {
      method: "POST",
      body: form,
      headers: form.getHeaders(),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Transcribe failed: ${res.status}`);
    }
    return res.json();
  }

  async transcribeUrl(url, { language } = {}) {
    const form = new FormData();
    form.append("url", url);
    if (language) form.append("language", language);

    const res = await fetch(`${this.baseUrl}/transcribe/url`, {
      method: "POST",
      body: form,
      headers: form.getHeaders(),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Transcribe failed: ${res.status}`);
    }
    return res.json();
  }
}

export default WhisperClient;
