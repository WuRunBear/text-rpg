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

### 4. 前后端对接（2026-08-07，M1~M3 已实施）

按 `docs/前后端对接方案.md` 实施：

- **M1 后端会话接口 + 持久化**（已完成，curl 验证通过）：
  - `app/models/session.py` — Session / SessionCreate / SessionUpdate / SessionSummary 模型
  - `app/services/store.py` — JSON 文件存储层（create/get/list/delete/update，原子写 tmp+rename，进程内缓存写穿透），数据在 `app/data/sessions/{id}.json`（`config.py` 新增 `data_dir` 可覆盖）
  - `app/api/routes/sessions.py` — `POST/GET/PUT/DELETE /api/sessions`、`GET /api/sessions/{id}`，404 会话不存在
  - `app/api/routes/state.py` — 内存 dict 改走 store 落盘，会话不存在返回 404
  - `app/services/llm.py` — `test_connection` 忽略前端 base_url/api_key，改用 `.env` 配置（model_name 允许覆盖）
  - `backend/tests/test_store.py` — 6 个单测（`pytest` 已加入 requirements）
- **M2 前端切中转**（已完成，`npm run build` 通过）：
  - `src/services/llmService.ts` — `chat()`/`testConnection()` 改调 `/api/chat`、`/api/test-connection`；localStorage 只存 modelName，旧 apiKey/baseUrl 数据静默忽略
  - `src/components/LLMConfigScreen.vue` — 删 apiKey/baseUrl 输入与快捷配置，简化为模型名输入 + 常用模型 chips + 连接测试
- **M3 会话保存/恢复**（已完成）：
  - `src/services/sessionService.ts` — 会话 CRUD 封装
  - `ChatScreen.vue` / `DivinationChatScreen.vue` — 首次进入 `POST /api/sessions` 建会话（含问候语），每轮消息后 `PUT` 保存，加载时按 localStorage 存的 session id `GET` 恢复（404 则重建）
  - `src/types.ts` — 新增 `Session` / `SessionMessage` / `SessionSummary` 类型
- **M4 剩余**：会话列表入口（App.vue/LandingScreen，二期可选，未做）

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
2. **叙事引擎手动验证**：配置 LLM key 后验证 novel「继续」连贯叙事、rpg 指令推进后状态面板实时更新、NPC 台词符合 personality
3. **远程仓库**：用户建好仓库后推送 dev 分支

## 五之二、叙事引擎改造（2026-08-08 已完成）

按 `docs/叙事引擎改造方案.md` 完成统一叙事引擎（小说续写 + 文字 RPG）：

- **NPC 库**：`models/character.py`→`models/npc.py`（`CharacterCard`→`Npc`，新增 `role`）；存储 `data/characters`→`data/npcs`，`npc_store.migrate_legacy()` 启动自动迁移；路由 `/api/npcs`（旧 `/api/characters` 只读别名保留）
- **Story**：`models/story.py`（`NpcRole`/`Story`，mode/viewpoint/cast/lorebook_entry_ids）、`story_store.py`、`/api/stories` CRUD
- **叙事链路**：`services/narrator.py` 组装两模式两视角叙述者指令 + 人物卡 + 世界书 + 摘要 + rpg 状态块；`ChatRequest.continue`（JSON 别名 `continue`）触发续写指令；`memory.roll` 支持叙事摘要（narrative=True）；`/api/chat` 优先走 `session.story_id` 路径
- **RPG 硬状态**：`services/state_updater.py` 两段式提取 `{variables, goals, current_location, inventory}`，容错解析失败保留旧状态；rpg 模式每轮回复后自动更新，可用 `state_update_enabled`/`state_update_model` 控制
- **前端**：纯故事首页 `WelcomeScreen`；`NarrativeScreen`（继续按钮 + RPG 状态抽屉 + 导出，localStorage `ai-roleplay-story-{id}`）；`StoryManage/EditScreen`；`NpcManage/EditScreen`（原角色卡改名）；`ChatScreen.vue` 已删除；管理菜单 = 故事 / NPC库 / 导入 / 世界书 / Persona / 变量
- **验证**：后端 pytest 86 passed；前端 `npm run build` 通过

### 5. importer 增强（2026-08-09）：提取故事 + 世界观

- 世界观阶段（WORLD_PROMPT）新增 `story` 对象输出（title/mode/viewpoint/genre/style/world_setting/opening/protagonist），mode/viewpoint 由 AI 判断、前端可改、CLI `--mode` 覆盖
- `parse_world_response` → `(story, entries, names)`；`extract_stream` 首个事件 `("story", story)`；`extract()` → `(story, npcs, entries)`
- story.cast 与 lorebook_entry_ids 以名称占位，CLI/前端创建层解析为真实 id；world_setting/title 缺失有兜底
- CLI：`--commit` 先建 NPC/世界书再建故事；`--out` 分配 story id 并写 `stories/{id}.json`（产物目录可直接拷入数据目录落库）
- CLI 新增 `--retries N`：LLM 解析失败重试次数（默认 2）；**LLM 调用错误（如「模型未返回内容」/网络错误）同样纳入重试**，耗尽后报「AI 解析失败（重试 N 次）」并跳过该角色 / 中止并提示断点续提
- 前端导入页新增故事框架预览与创建；成功后跳转故事管理
- **验证**：后端 pytest 98 passed；前端 `npm run build` 通过

**环境**：测试用 `/www/server/pyporject_evn/textrpg/bin/python -m pytest -q`（backend 目录下）；前端 `npm install` 后 `npm run build`。

## 六、常用命令

```bash
# 前端
cd /home/wrb/data/code/ai/text-rpg/frontend
npm run dev          # 开发服务器（5173，被占用自动换端口）
npm run build        # 构建

# 后端
cd /home/wrb/data/code/ai/text-rpg/backend
.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
/www/server/pyporject_evn/textrpg/bin/python -m pytest -q   # 单测

# 镜像源
# 克隆 GitHub 仓库加前缀：https://ghfast.top/https://github.com/...
# pip 安装加参数：-i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 七、前后端接口验证清单（curl）

```bash
# 后端（backend/ 目录）启动后：
curl -X POST localhost:8000/api/sessions -H 'Content-Type: application/json' \
  -d '{"role_id":"zhangxuefeng","role_name":"张雪峰","system_prompt":"你是张雪峰","messages":[{"role":"assistant","content":"你好"}]}'
#  → 201，返回含 id

curl localhost:8000/api/sessions
#  → 会话摘要列表（按 updated_at 倒序，不含 messages）

curl localhost:8000/api/sessions/<id>
#  → 完整会话（含 messages、game_state）

curl -X PUT localhost:8000/api/sessions/<id> -H 'Content-Type: application/json' \
  -d '{"messages":[{"role":"assistant","content":"你好"},{"role":"user","content":"帮我分析计算机专业"}]}'
#  → 更新后的完整会话（每轮对话后前端调用此接口）

curl -X PUT localhost:8000/api/sessions/<id>/state -H 'Content-Type: application/json' \
  -d '{"variables":{},"goals":[],"current_location":"","inventory":[]}'
#  → 更新游戏状态并落盘

curl -o /dev/null -w '%{http_code}' localhost:8000/api/sessions/<不存在id>   # → 404
curl -o /dev/null -w '%{http_code}' -X DELETE localhost:8000/api/sessions/<id>  # → 204，再删一次 404

curl -X POST localhost:8000/api/chat -H 'Content-Type: application/json' \
  -d '{"system_prompt":"你是张雪峰","history":[],"user_input":"你好"}'
#  → 未配 key 时 502 {"detail":"未配置 LLM_API_KEY..."}；配好后返回 {"content":"..."}

# 持久化验证：杀掉 uvicorn 重启后，GET /api/sessions 数据仍在
# 前端链路：npm run dev 后访问 http://localhost:5173，/api 由 vite 代理到 8000
```
