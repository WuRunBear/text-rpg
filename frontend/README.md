# AI Roleplay Vue

AI Roleplay Vue 是一个基于 Vue 3、TypeScript 和 Vite 构建的 AI 角色扮演对话应用。项目提供多种预设角色、自定义角色创建、塔罗占卜对话、AI 模型配置和聊天记录导出能力，适合用于搭建轻量级 AI 角色对话体验。

## Features

- **多角色对话**：内置张雪峰、童锦程、Elon Musk 等不同风格的角色。
- **自定义角色**：支持填写角色名称、描述，并上传 `.txt` / `.md` 素材作为角色背景。
- **塔罗占卜模式**：提供独立的灵境占卜师对话界面。
- **AI 模型配置**：支持 OpenAI 兼容接口，用户可配置 API 地址、API Key 和模型名称。
- **快捷配置管理**：支持保存、切换和删除常用模型配置。
- **连接测试**：可在应用内测试模型接口是否可用。
- **聊天建议词**：每个角色提供预设问题，快速开始对话。
- **长图导出**：支持将当前聊天内容导出为图片。
- **主题切换**：支持浅色和深色主题。
- **响应式界面**：适配桌面端和移动端浏览器。

## Tech Stack

- [Vue 3](https://vuejs.org/)
- [TypeScript](https://www.typescriptlang.org/)
- [Vite](https://vite.dev/)
- [Lucide Vue Next](https://lucide.dev/)
- [html2canvas](https://html2canvas.hertzen.com/)

## Project Structure

```text
ai-roleplay-vue/
├── public/                 # Static assets
├── src/
│   ├── components/          # Vue components and screens
│   ├── services/            # LLM API service
│   ├── App.vue              # App state and screen routing
│   ├── main.ts              # App entry
│   ├── style.css            # Global styles
│   └── types.ts             # Role and message definitions
├── index.html
├── package.json
├── package-lock.json
├── tsconfig.json
└── vite.config.ts
```

## Getting Started

### Prerequisites

Install Node.js and npm first.

```bash
node --version
```

```bash
npm --version
```

Recommended versions:

- Node.js 20 or later
- npm 10 or later

### Installation

Clone the repository.

```bash
git clone https://github.com/1L426/ai-roleplay-vue.git
```

Enter the project directory.

```bash
cd ai-roleplay-vue
```

Install dependencies.

```bash
npm install
```

Start the development server.

```bash
npm run dev
```

Open the local URL printed in the terminal, usually:

```bash
http://localhost:5173
```

## Build

Run type checking and production build.

```bash
npm run build
```

Preview the production build locally.

```bash
npm run preview
```

## AI Model Configuration

The app does not include any API key by default. Configure your own model in the app:

1. Open the app.
2. Click the settings icon.
3. Fill in the API address.
4. Fill in your API Key.
5. Fill in the model name.
6. Click **测试连接** to verify the connection.
7. Click **保存配置**.

Example OpenAI-compatible API address:

```text
https://api.example.com/v1/chat/completions
```

Example model name:

```text
gpt-4o
```

> Do not commit real API keys, tokens, `.env` files, or local configuration files to the repository.

## Available Scripts

Start the development server.

```bash
npm run dev
```

Build the project.

```bash
npm run build
```

Preview the production build.

```bash
npm run preview
```

## Notes

- `node_modules/` is not committed. Install dependencies with `npm install`.
- `dist/` is not committed. Generate it locally with `npm run build`.
- API keys are stored only in the browser local storage after users configure them in the app.
- Local assistant/session folders such as `.claude/` and `.omc/` are ignored.

## Maintainer

- [1L426](https://github.com/1L426)

## License

No license has been specified yet.
