# 发布到 GitHub

本地已完成 `git init` 和首次提交。按以下步骤推送到 GitHub。

## 方式一：网页创建仓库（推荐）

1. 打开 https://github.com/new
2. 填写仓库名，例如：`whisper-transcription`
3. 选择 **Public**，**不要**勾选 “Add a README”（本地已有）
4. 点击 **Create repository**
5. 在本地项目目录执行（把 `YOUR_USERNAME` 换成你的 GitHub 用户名）：

```bash
cd e:/my-project/whisper

git remote add origin https://github.com/YOUR_USERNAME/whisper-transcription.git
git branch -M main
git push -u origin main
```

## 方式二：使用 GitHub CLI

```bash
# 安装并登录（若尚未安装）
winget install GitHub.cli
gh auth login

cd e:/my-project/whisper
gh repo create whisper-transcription --public --source=. --remote=origin --push
```

## 文档说明

| 文件 | 内容 |
|------|------|
| [README.md](../README.md) | 项目介绍、快速开始、API 概览 |
| [docs/使用指南.md](使用指南.md) | 详细使用说明、Swagger 教程、常见问题 |

推送成功后，GitHub 仓库首页会自动展示 `README.md`。
