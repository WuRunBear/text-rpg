# Text-RPG 项目开发记录

> 更新日期：2026-08-07
> 本文件用于跨会话继续开发，记录了项目背景、已完成工作和环境信息。

## 一、项目概述

**目标**：文字角色扮演（AI Roleplay）Web 应用，用户与 AI 角色对话互动。

**技术栈**：
- 前端：Vue 3 + TypeScript + Vite，基于 `1L426/ai-roleplay-vue` 二次开发
- 后端：Python FastAPI（参考 `vegu-ai/talemate` 设计自建）
- 架构：前后端分离，接大模型 API（OpenAI 兼容）生成剧情

**项目路径**：`/home/wrb/data/code/ai/text-rpg`

## 二、Git 状态

- 仓库：项目根目录 `/home/wrb/data/code/ai/text-rpg`（本地仓库）
- 分支：`dev`（当前）、`main`
- 提交历史：`00f8422 初始化项目：ai-roleplay-vue 前端 + FastAPI 后端`
- 远程仓库：**尚未创建**，等用户建好后 `git remote add origin <地址> && git push -u origin dev`
- 说明：frontend 原是模板 git 仓库，已删除其 `.git` 归入主仓库统一管理

## 三、已完成工作

### 1. 前端（frontend/）

- 从 GitHub 克隆 `1L426/ai-roleplay-vue`（Vue3 + TS + Vite），依赖已安装，`npm run build` 通过
- `package.json` 改名为 `text-rpg-frontend`
- `vite.config.ts` 配置了 `/api` 代理到 `http://localhost:8000`（指向 Python 后端）
- git remote 已恢复为官方地址 `https://github.com/1L426/ai-roleplay-vue.git`

**模板自带功能**：
- 5 个预设角色：张雪峰、童锦程、Elon Musk、自定义角色、灵境占卜师（塔罗）
- 自定义角色创建（上传 .txt/.md 素材作为角色背景）
- OpenAI 兼容 API 配置（API 地址/Key/模型名，存浏览器 localStorage）
- 连接测试、快捷配置管理、聊天建议词、长图导出（html2canvas）、浅深主题、响应式

**前端结构**：`src/components/`（LandingScreen、ChatScreen、CustomSetupScreen、DivinationChatScreen、LLMConfigScreen 等）、`src/services/llmService.ts`、`src/types.ts`（角色定义含 systemPrompt）

### 2. 后端（backend/）

- FastAPI 骨架，`requirements.txt` + `backend/.venv` 已就绪
- `app/main.py` — 入口，CORS 允许 5173/5174
- `app/config.py` — pydantic-settings 配置，支持 `.env`
- `app/services/llm.py` — OpenAI 兼容 LLM 服务（chat / test_connection）
- `app/models/game_state.py` — 游戏状态模型（参考 talemate 的 GameState 设计）
- API 路由：
  - `POST /api/chat`（system_prompt + history + user_input）
  - `POST /api/test-connection`
  - `GET/POST/PUT /api/sessions/{id}/state`（内存版会话状态）
  - `GET /api/health`

**已验证**：uvicorn 启动正常，health/state 接口 OK，chat 未配 key 时正确报错

### 3. 环境配置（重要）

- **GitHub 直连不通**，需走代理：`https://ghfast.top/https://github.com/...`
- **Python**：系统 3.10.12，原无 pip（无 sudo），已用阿里云镜像装好用户级 pip
  - `python3 -m pip --version` → pip 26.2.1
  - 后端依赖安装走清华镜像：`-i https://pypi.tuna.tsinghua.edu.cn/simple`
- **venv**：`backend/.venv`（用 `--without-pip` + get-pip 创建）
- talemate 参考代码在 `/tmp/opencode/talemate`（临时目录，重启可能丢失）

## 四、talemate 设计参考要点

仓库：`vegu-ai/talemate`（Python，AGPL-3.0），AI 角色扮演，强叙事 + 世界状态追踪
- `src/talemate/agents/` — 多代理：conversation（对话）、narrator（叙述）、summarize（总结）、world_state（世界状态）、director（导演）、memory（记忆）、creator（角色/场景创建）
- `src/talemate/client/` — 多 API 适配：openai、deepseek、anthropic、google、ollama、koboldcpp 等
- `src/talemate/game/` — game state / schema（Condition 条件系统）
- 长期记忆、时间流逝追踪、Jinja2 提示词模板

## 五、下一步计划（待办）

1. **配置 `.env`**：复制 `backend/.env.example` 为 `.env`，填入 LLM_API_KEY
2. **前后端联调**：验证前端 chat → vite 代理 → FastAPI → LLM API 链路
3. **角色管理**：把角色定义（systemPrompt 等）迁移到后端管理（参考 talemate 的角色系统）
4. **世界状态/游戏机制**：实现类似 talemate 的 GameState、条件系统、目标追踪
5. **会话持久化**：目前状态存内存，后续接 SQLite/文件存储
6. **远程仓库**：用户建好仓库后推送 dev 分支

## 六、常用命令

```bash
# 前端
cd /home/wrb/data/code/ai/text-rpg/frontend
npm run dev          # 开发服务器（5173，被占用自动换端口）
npm run build        # 构建

# 后端
cd /home/wrb/data/code/ai/text-rpg/backend
.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000

# 镜像源
# 克隆 GitHub 仓库加前缀：https://ghfast.top/https://github.com/...
# pip 安装加参数：-i https://pypi.tuna.tsinghua.edu.cn/simple
```
