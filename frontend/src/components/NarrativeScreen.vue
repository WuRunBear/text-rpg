<script setup lang="ts">
import { ref, computed, nextTick, watch, onMounted } from 'vue';
import { ArrowLeft, Share, Send, Loader2, Play, X, MapPin } from 'lucide-vue-next';
import type { Message, SessionMessage, Story, GameState } from '../types';
import { chat } from '../services/llmService';
import { createStorySession, getSession } from '../services/sessionService';
import { readCharacterTheme } from '../theme';

const props = defineProps<{
  story: Story;
}>();

const emit = defineEmits<{
  back: [];
  toast: [msg: string, type: 'success' | 'error'];
}>();

const SESSION_KEY = (storyId: string) => `ai-roleplay-story-${storyId}`;

const theme = readCharacterTheme(props.story);

const messages = ref<Message[]>([]);
const inputValue = ref('');
const isTyping = ref(false);
const sessionId = ref('');
const scrollEl = ref<HTMLDivElement | null>(null);
const exportEl = ref<HTMLDivElement | null>(null);
const exporting = ref(false);

const stateOpen = ref(false);
const gameState = ref<GameState>({
  variables: {},
  goals: [],
  current_location: '',
  inventory: [],
});

const isRpg = computed(() => props.story.mode === 'rpg');
const placeholder = computed(() =>
  isRpg.value
    ? '输入指令，如：向北走 / 查看背包 / 和门卫对话'
    : '输入故事走向，或点「继续」…'
);

function toLocalMessage(m: SessionMessage, index: number): Message {
  return {
    id: `restored-${index}`,
    role: m.role,
    content: m.content,
    timestamp: new Date(),
  };
}

function persistSessionId(id: string) {
  sessionId.value = id;
  localStorage.setItem(SESSION_KEY(props.story.id), id);
}

function applySession(session: { messages: SessionMessage[]; game_state: GameState }) {
  messages.value = session.messages.map(toLocalMessage);
  gameState.value = session.game_state ?? gameState.value;
}

async function refreshState() {
  if (!sessionId.value || !isRpg.value) return;
  try {
    const session = await getSession(sessionId.value);
    gameState.value = session.game_state ?? gameState.value;
  } catch {
    // 状态刷新失败不阻塞交互
  }
}

async function createNewSession(): Promise<void> {
  const session = await createStorySession(props.story.id);
  persistSessionId(session.id);
  applySession(session);
}

onMounted(async () => {
  const savedId = localStorage.getItem(SESSION_KEY(props.story.id));
  if (savedId) {
    try {
      const session = await getSession(savedId);
      persistSessionId(session.id);
      applySession(session);
      return;
    } catch {
      // 会话已不存在，重新创建
    }
  }
  try {
    await createNewSession();
  } catch (err: any) {
    emit('toast', `会话创建失败：${err.message || '未知错误'}`, 'error');
  }
});

watch(messages, () => {
  nextTick(() => {
    if (scrollEl.value) {
      scrollEl.value.scrollTop = scrollEl.value.scrollHeight;
    }
  });
}, { deep: true });

async function handleSend() {
  if (!inputValue.value.trim() || isTyping.value) return;
  const userMsg: Message = {
    id: Date.now().toString(),
    role: 'user',
    content: inputValue.value,
    timestamp: new Date(),
  };
  messages.value.push(userMsg);
  const userInput = inputValue.value;
  inputValue.value = '';
  isTyping.value = true;

  try {
    const response = await chat(sessionId.value, userInput, false);
    messages.value.push({
      id: (Date.now() + 1).toString(),
      role: 'assistant',
      content: response,
      timestamp: new Date(),
    });
    await refreshState();
  } catch (err: any) {
    emit('toast', err.message || '请求失败', 'error');
  } finally {
    isTyping.value = false;
  }
}

async function handleContinue() {
  if (isTyping.value) return;
  isTyping.value = true;
  try {
    const response = await chat(sessionId.value, '', true);
    messages.value.push({
      id: Date.now().toString(),
      role: 'assistant',
      content: response,
      timestamp: new Date(),
    });
    await refreshState();
  } catch (err: any) {
    emit('toast', err.message || '续写失败', 'error');
  } finally {
    isTyping.value = false;
  }
}

function timeStr(d: Date) {
  return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

async function handleExport() {
  if (messages.value.length === 0) return;
  exporting.value = true;
  emit('toast', '正在生成长图...', 'success');
  try {
    const { default: html2canvas } = await import('html2canvas');
    if (!exportEl.value) return;
    const canvas = await html2canvas(exportEl.value, { scale: 2, useCORS: true, backgroundColor: '#faf9f7', logging: false });
    const link = document.createElement('a');
    link.download = `叙事-${props.story.title}-${new Date().toISOString().slice(0, 10)}.png`;
    link.href = canvas.toDataURL('image/png');
    link.click();
    emit('toast', '导出成功！', 'success');
  } catch (err: any) {
    emit('toast', '导出失败：' + err.message, 'error');
  } finally {
    exporting.value = false;
  }
}

const stateVars = computed(() => {
  return Object.entries(gameState.value.variables ?? {});
});
</script>

<template>
  <div class="chat-screen">
    <!-- 顶栏 -->
    <header class="chat-header glass-panel">
      <div class="chat-header-inner">
        <div class="header-left">
          <button class="icon-btn" @click="emit('back')" aria-label="返回" title="返回">
            <ArrowLeft :size="20" />
          </button>
          <div class="header-role-info">
            <h1>{{ story.title }}</h1>
            <p class="story-meta">
              <span class="mode-badge" :class="story.mode">
                {{ story.mode === 'novel' ? '小说续写' : '文字冒险' }}
              </span>
              <span class="vp-label">{{ story.viewpoint === 'protagonist' ? '主角视角' : '导演视角' }}</span>
            </p>
          </div>
        </div>
        <div class="header-right">
          <button class="continue-btn" :disabled="isTyping" @click="handleContinue" title="继续续写">
            <Play :size="16" />
            <span>继续</span>
          </button>
          <button v-if="isRpg" class="vars-btn" @click="stateOpen = true" aria-label="状态面板" title="状态面板">
            <MapPin :size="18" />
          </button>
          <button class="export-btn" @click="handleExport" :disabled="exporting || messages.length === 0"
            :style="{ background: theme.primaryColor }">
            <Share v-if="!exporting" :size="16" />
            <Loader2 v-else :size="16" class="spin" />
            <span>导出</span>
          </button>
        </div>
      </div>
    </header>

    <!-- 消息区 -->
    <main class="chat-main">
      <div ref="scrollEl" class="chat-scroll">
        <div class="chat-messages">
          <div v-if="messages.length === 0 && !isTyping" class="empty-hint-box">
            <p>{{ story.opening || '故事即将开始……' }}</p>
            <p class="empty-sub">{{ isRpg ? '输入指令或点击「继续」推进剧情。' : '输入故事走向，或点击「继续」。' }}</p>
          </div>

          <div
            v-for="msg in messages"
            :key="msg.id"
            class="message message-animate"
            :class="msg.role === 'user' ? 'msg-user' : 'msg-assistant'"
          >
            <div v-if="msg.role === 'assistant'" class="msg-label" :style="{ color: theme.iconColor }">
              {{ story.title }} · 叙述者
            </div>
            <div
              class="msg-bubble"
              :class="msg.role === 'user' ? 'bubble-user' : 'bubble-ai'"
              :style="msg.role === 'user'
                ? { background: theme.bubbleUserBg, color: theme.bubbleUserText }
                : {}"
            >
              <p>{{ msg.content }}</p>
            </div>
            <div class="msg-time">
              {{ timeStr(msg.timestamp) }}
            </div>
          </div>

          <!-- 打字中 -->
          <div v-if="isTyping" class="message msg-assistant">
            <div class="msg-label" :style="{ color: theme.iconColor }">叙述者正在构思...</div>
            <div class="msg-bubble bubble-ai">
              <div class="typing-dots">
                <span class="typing-dot" :style="{ background: theme.iconColor + '66' }"></span>
                <span class="typing-dot" :style="{ background: theme.iconColor + '66' }"></span>
                <span class="typing-dot" :style="{ background: theme.iconColor + '66' }"></span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>

    <!-- 输入区 -->
    <div class="chat-input-area">
      <div class="chat-input-wrapper">
        <div class="input-row">
          <button class="continue-btn inline-continue" :disabled="isTyping" @click="handleContinue" title="继续续写">
            <Play :size="20" />
          </button>
          <textarea
            v-model="inputValue"
            @keydown.enter.prevent="handleSend"
            :placeholder="placeholder"
            rows="1"
            class="chat-textarea"
          ></textarea>
          <button
            class="send-btn"
            :disabled="!inputValue.trim() || isTyping"
            :style="{ background: inputValue.trim() ? theme.primaryColor : '' }"
            @click="handleSend"
            aria-label="发送"
            title="发送"
          >
            <Send :size="20" />
          </button>
        </div>
      </div>
    </div>

    <!-- 状态抽屉 -->
    <Transition name="drawer">
      <div v-if="stateOpen" class="var-overlay" @click.self="stateOpen = false">
        <div class="var-drawer glass-panel">
          <div class="var-drawer-header">
            <span class="var-drawer-title">角色状态</span>
            <button class="icon-btn" @click="stateOpen = false" aria-label="关闭" title="关闭">
              <X :size="20" />
            </button>
          </div>
          <div class="state-section">
            <span class="state-label">当前位置</span>
            <span class="state-value">{{ gameState.current_location || '未知' }}</span>
          </div>
          <div class="state-section">
            <span class="state-label">背包</span>
            <span class="state-value">{{ gameState.inventory?.length ? gameState.inventory.join('、') : '（空）' }}</span>
          </div>
          <div class="state-section">
            <span class="state-label">属性</span>
            <div v-if="stateVars.length" class="state-rows">
              <div v-for="[k, v] in stateVars" :key="k" class="state-row">
                <span>{{ k }}</span>
                <span>{{ String(v) }}</span>
              </div>
            </div>
            <span v-else class="state-value">（无）</span>
          </div>
          <div class="state-section">
            <span class="state-label">目标</span>
            <div v-if="gameState.goals?.length" class="goal-list">
              <div v-for="g in gameState.goals" :key="g.id" class="goal-item" :class="{ done: g.status }">
                <span class="goal-check">{{ g.status ? '✓' : '○' }}</span>
                <span>{{ g.description }}</span>
              </div>
            </div>
            <span v-else class="state-value">（暂无）</span>
          </div>
        </div>
      </div>
    </Transition>

    <!-- 隐藏导出容器 -->
    <div ref="exportEl" class="export-container">
      <div class="export-content">
        <div class="export-header">
          <div>
            <h2>{{ story.title }}</h2>
            <p>{{ story.mode === 'novel' ? '小说续写' : '文字冒险' }} · {{ story.viewpoint === 'protagonist' ? '主角视角' : '导演视角' }} · 导出时间：{{ new Date().toLocaleString() }}</p>
          </div>
        </div>
        <div v-for="msg in messages" :key="msg.id" class="export-msg" :style="{ alignItems: msg.role === 'user' ? 'flex-end' : 'flex-start' }">
          <span v-if="msg.role === 'assistant'" class="export-label" :style="{ color: theme.iconColor }">叙述者</span>
          <div
            class="export-bubble"
            :style="{
              background: msg.role === 'user' ? theme.bubbleUserBg : theme.bubbleAiBg,
              color: msg.role === 'user' ? '#fff' : '#1a1612',
              border: msg.role === 'assistant' ? `1px solid ${theme.bubbleAiBorder}` : 'none',
              borderRadius: msg.role === 'user' ? '32px 32px 4px 32px' : '32px 32px 32px 4px',
            }"
          >{{ msg.content }}</div>
          <span class="export-time">{{ timeStr(msg.timestamp) }}</span>
        </div>
        <div class="export-footer">由灵境奥秘叙事引擎生成 · {{ new Date().getFullYear() }}</div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.chat-screen {
  width: 100%;
  height: 100vh;
  display: flex;
  flex-direction: column;
  position: relative;
  background: var(--surface);
  animation: fade-in 0.3s ease;
}

.chat-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 50;
  border-bottom: 1px solid var(--outline-variant);
}
.chat-header-inner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 800px;
  margin: 0 auto;
  padding: 12px 24px;
}
.header-left { display: flex; align-items: center; gap: 12px; }
.header-right { display: flex; align-items: center; gap: 12px; }
.icon-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--on-surface);
  padding: 6px;
  border-radius: 50%;
  display: flex;
  transition: background 0.2s;
}
[data-theme="dark"] .icon-btn { color: #ffffff; }
.icon-btn:hover { background: var(--outline-variant); }
.header-role-info h1 { font-size: 18px; font-weight: 700; color: var(--on-surface); }
.story-meta { display: flex; align-items: center; gap: 8px; margin-top: 2px; }
.mode-badge { padding: 2px 10px; border-radius: 50px; font-size: 11px; font-weight: 700; }
.mode-badge.novel { background: var(--secondary-container); color: var(--secondary); }
.mode-badge.rpg { background: var(--primary-container); color: var(--primary); }
.vp-label { font-size: 11px; color: var(--on-surface-variant); }

.continue-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 18px;
  border-radius: 50px;
  border: 1px solid var(--outline-variant);
  background: var(--surface-container-lowest);
  color: var(--on-surface);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: var(--font-sans);
  transition: all 0.2s;
}
.continue-btn:hover { border-color: var(--primary); color: var(--primary); }
.continue-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.inline-continue { width: 40px; height: 40px; padding: 0; justify-content: center; flex-shrink: 0; }

.vars-btn {
  width: 38px;
  height: 38px;
  border-radius: 50%;
  border: 1px solid var(--outline-variant);
  background: var(--surface-container-lowest);
  color: var(--on-surface-variant);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}
.vars-btn:hover { color: var(--primary); border-color: var(--primary); }

.export-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 20px;
  border-radius: 50px;
  border: none;
  background: var(--primary);
  color: var(--on-primary);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  font-family: var(--font-sans);
  transition: all 0.2s;
}
[data-theme="dark"] .export-btn { color: #ffffff; }
.export-btn:hover { box-shadow: 0 4px 16px var(--shadow-lg); }
.export-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.spin { animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

.chat-main {
  flex: 1;
  overflow: hidden;
  position: relative;
  padding-top: 80px;
  padding-bottom: 120px;
}
.chat-scroll { height: 100%; overflow-y: auto; padding: 0 24px; }
.chat-messages { max-width: 700px; margin: 0 auto; padding: 48px 0; }

.empty-hint-box {
  text-align: center;
  padding: 48px 24px;
  color: var(--on-surface-variant);
  font-size: 15px;
  line-height: 1.7;
}
.empty-sub { font-size: 12px; color: var(--outline); margin-top: 8px; }

.message { display: flex; flex-direction: column; max-width: 85%; margin-bottom: 32px; }
.msg-user { margin-left: auto; align-items: flex-end; }
.msg-assistant { align-items: flex-start; }
.msg-label {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  margin-left: 16px;
  margin-bottom: 4px;
}
.msg-bubble { padding: 20px 24px; border-radius: 32px; line-height: 1.7; box-shadow: 0 8px 32px var(--shadow); }
.bubble-user { background: var(--primary); color: var(--on-primary); border-top-right-radius: 4px; }
.bubble-ai {
  background: var(--surface-container-lowest);
  color: var(--on-surface);
  border-top-left-radius: 4px;
  border: 1px solid var(--outline-variant);
}
[data-theme="dark"] .bubble-ai {
  background: rgba(40, 40, 50, 0.95) !important;
  color: #f0ece4 !important;
  border: 1px solid rgba(255, 255, 255, 0.12) !important;
}
.msg-bubble p { font-size: 15px; white-space: pre-wrap; }
.msg-time { margin-top: 8px; font-size: 10px; color: var(--outline); margin-inline: 16px; }

.typing-dots { display: flex; gap: 4px; }
.typing-dots span { width: 8px; height: 8px; border-radius: 50%; background: var(--outline); }

.chat-input-area { position: fixed; bottom: 0; left: 0; right: 0; z-index: 40; }
.chat-input-wrapper { max-width: 700px; margin: 0 auto; padding: 0 16px 32px; }
.input-row {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  background: var(--surface-container-low);
  border-radius: 24px;
  padding: 8px 8px 8px 8px;
  border-bottom: 2px solid var(--primary);
  transition: border-color 0.2s;
}
.chat-textarea {
  flex: 1;
  border: none;
  background: transparent;
  resize: none;
  font-family: var(--font-sans);
  font-size: 15px;
  color: var(--on-surface);
  padding: 8px 0;
  line-height: 1.5;
  max-height: 128px;
  min-height: 48px;
  outline: none;
}
.chat-textarea::placeholder { color: var(--outline); }
.send-btn {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  border: none;
  background: var(--primary);
  color: var(--on-primary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 4px 16px var(--shadow-lg);
  transition: all 0.2s;
}
.send-btn:hover { box-shadow: 0 4px 16px var(--shadow-lg); }
.send-btn:active { transform: scale(0.9); }
.send-btn:disabled { opacity: 0.4; cursor: not-allowed; box-shadow: none; }

.var-overlay {
  position: fixed;
  inset: 0;
  z-index: 60;
  background: rgba(0, 0, 0, 0.3);
  display: flex;
  justify-content: flex-end;
}
.var-drawer {
  width: 100%;
  max-width: 420px;
  height: 100%;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  background: var(--surface-container-lowest);
  border-left: 1px solid var(--outline-variant);
  box-shadow: -8px 0 32px rgba(0, 0, 0, 0.1);
  overflow-y: auto;
}
.var-drawer-header { display: flex; align-items: center; justify-content: space-between; }
.var-drawer-title { font-family: var(--font-headline); font-size: 18px; font-weight: 700; color: var(--on-surface); }

.state-section { display: flex; flex-direction: column; gap: 6px; }
.state-label { font-size: 12px; font-weight: 700; color: var(--on-surface-variant); text-transform: uppercase; letter-spacing: 0.05em; }
.state-value { font-size: 14px; color: var(--on-surface); line-height: 1.6; }
.state-rows { display: flex; flex-direction: column; gap: 4px; }
.state-row { display: flex; justify-content: space-between; font-size: 14px; color: var(--on-surface); }
.goal-list { display: flex; flex-direction: column; gap: 6px; }
.goal-item { display: flex; gap: 8px; font-size: 14px; color: var(--on-surface); align-items: flex-start; }
.goal-item.done { color: var(--outline); text-decoration: line-through; }
.goal-check { flex-shrink: 0; }

.drawer-enter-active, .drawer-leave-active { transition: opacity 0.25s ease; }
.drawer-enter-active .var-drawer, .drawer-leave-active .var-drawer { transition: transform 0.25s ease; }
.drawer-enter-from, .drawer-leave-to { opacity: 0; }
.drawer-enter-from .var-drawer, .drawer-leave-to .var-drawer { transform: translateX(100%); }

.export-container { position: fixed; left: -9999px; top: 0; width: 800px; padding: 40px; background: #faf9f7; }
.export-content { font-family: 'Inter', sans-serif; }
.export-header { display: flex; align-items: center; gap: 16px; margin-bottom: 32px; padding-bottom: 20px; border-bottom: 2px solid #e8e4dd; }
.export-header h2 { font-size: 24px; font-weight: 800; margin: 0; color: #1a1612; }
.export-header p { font-size: 14px; color: #5c5549; margin: 4px 0 0; }
.export-msg { display: flex; flex-direction: column; margin-bottom: 16px; max-width: 100%; }
.export-label { font-size: 12px; font-weight: 700; margin-left: 16px; margin-bottom: 4px; text-transform: uppercase; letter-spacing: 0.1em; }
.export-bubble { padding: 14px 18px; max-width: 80%; font-size: 15px; line-height: 1.6; }
.export-time { font-size: 11px; color: #8c8578; margin-top: 4px; margin-inline: 16px; }
.export-footer { margin-top: 32px; padding-top: 16px; border-top: 1px solid #e8e4dd; text-align: center; font-size: 12px; color: #8c8578; }
</style>
