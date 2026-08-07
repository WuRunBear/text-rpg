<script setup lang="ts">
import { ref, nextTick, watch, onMounted } from 'vue';
import { ArrowLeft, Send, Sparkles, Star, Moon, Sun, Eye } from 'lucide-vue-next';
import type { RoleConfig, Message, SessionMessage } from '../types';
import { chat } from '../services/llmService';
import { createSession, getSession, updateSession } from '../services/sessionService';
import { getGreeting } from '../types';

const props = defineProps<{
  role: RoleConfig;
}>();

const emit = defineEmits<{
  back: [];
  toast: [msg: string, type: 'success' | 'error'];
}>();

const SESSION_KEY = (roleId: string) => `ai-roleplay-session-${roleId}`;

const messages = ref<Message[]>([]);
const inputValue = ref('');
const isTyping = ref(false);
const sessionId = ref('');
const scrollEl = ref<HTMLDivElement | null>(null);

function toSessionMessage(m: Message): SessionMessage {
  return { role: m.role, content: m.content };
}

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
  localStorage.setItem(SESSION_KEY(props.role.id), id);
}

async function createNewSession(): Promise<void> {
  const greeting = getGreeting(props.role);
  const greetingMsg: SessionMessage = { role: 'assistant', content: greeting };
  const session = await createSession(props.role.id, props.role.name, props.role.systemInstruction, [greetingMsg]);
  persistSessionId(session.id);
  messages.value = [toLocalMessage(greetingMsg, 0)];
}

async function saveMessages() {
  if (!sessionId.value) return;
  try {
    await updateSession(sessionId.value, { messages: messages.value.map(toSessionMessage) });
  } catch (err: any) {
    emit('toast', `会话保存失败：${err.message || '未知错误'}`, 'error');
  }
}

onMounted(async () => {
  const savedId = localStorage.getItem(SESSION_KEY(props.role.id));
  if (savedId) {
    try {
      const session = await getSession(savedId);
      persistSessionId(session.id);
      messages.value = session.messages.map(toLocalMessage);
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
    const history = messages.value.slice(0, -1);
    const response = await chat(props.role.systemInstruction, history, userInput);
    messages.value.push({
      id: (Date.now() + 1).toString(),
      role: 'assistant',
      content: response,
      timestamp: new Date(),
    });
    await saveMessages();
  } catch (err: any) {
    emit('toast', err.message || '占卜请求失败', 'error');
  } finally {
    isTyping.value = false;
  }
}

function timeStr(d: Date) {
  return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}
</script>

<template>
  <div class="divination-screen">
    <!-- 星空背景 -->
    <div class="starfield">
      <div class="star" v-for="n in 30" :key="n" :style="{
        left: Math.random() * 100 + '%',
        top: Math.random() * 100 + '%',
        animationDelay: Math.random() * 4 + 's',
        animationDuration: (2 + Math.random() * 3) + 's',
        width: (1 + Math.random() * 2) + 'px',
        height: (1 + Math.random() * 2) + 'px',
      }"></div>
    </div>

    <!-- 顶栏 -->
    <header class="divination-header">
      <div class="header-glow"></div>
      <div class="divination-header-inner">
        <div class="header-left">
          <button class="icon-btn" @click="emit('back')" aria-label="返回" title="返回">
            <ArrowLeft :size="20" />
          </button>
          <div class="header-title-area">
            <Sparkles :size="16" class="title-icon" />
            <div>
              <h1>灵境占卜</h1>
              <p>塔罗 · 占星 · 命运解读</p>
            </div>
          </div>
        </div>
        <div class="header-orbs">
          <Moon :size="18" class="orb-icon" />
          <Star :size="14" class="orb-icon" />
          <Sun :size="16" class="orb-icon" />
        </div>
      </div>
    </header>

    <!-- 浮动占卜装饰 -->
    <div class="divination-decor">
      <div class="decor-symbol float-icon" style="top: 140px; left: 30px; transform: rotate(15deg);">
        <Sparkles :size="100" color="rgba(124, 58, 237, 0.08)" />
      </div>
      <div class="decor-symbol float-icon" style="bottom: 180px; right: 30px; transform: rotate(-15deg);">
        <Eye :size="130" color="rgba(124, 58, 237, 0.06)" />
      </div>
      <div class="decor-symbol float-icon" style="top: 300px; right: 60px; transform: rotate(8deg);">
        <Star :size="80" color="rgba(167, 139, 250, 0.07)" />
      </div>
    </div>

    <!-- 消息区 -->
    <main class="divination-main">
      <div ref="scrollEl" class="divination-scroll">
        <div class="divination-messages">
          <!-- 角色介绍 -->
          <div class="oracle-intro">
            <div class="oracle-avatar-ring">
              <div class="oracle-avatar">
                <img v-if="role.avatarImg" :src="role.avatarImg" :alt="role.name" class="avatar-img" />
                <Sparkles v-else :size="32" />
              </div>
            </div>
            <h2>灵境占卜师</h2>
            <div class="oracle-badges">
              <span class="oracle-badge">塔罗占卜</span>
              <span class="oracle-badge">命运解读</span>
            </div>
            <p class="oracle-desc">星辰为汝排列，揭示命运的隐藏真相</p>
          </div>

          <!-- 消息列表 -->
          <div
            v-for="msg in messages"
            :key="msg.id"
            class="message message-animate"
            :class="msg.role === 'user' ? 'msg-user' : 'msg-oracle'"
          >
            <div v-if="msg.role === 'assistant'" class="msg-oracle-label">
              <Sparkles :size="12" />
              灵境占卜师
            </div>
            <div
              class="msg-bubble"
              :class="msg.role === 'user' ? 'bubble-user' : 'bubble-oracle'"
            >
              <p>{{ msg.content }}</p>
            </div>
            <div class="msg-time">
              {{ timeStr(msg.timestamp) }}
            </div>
          </div>

          <!-- 打字中 -->
          <div v-if="isTyping" class="message msg-oracle">
            <div class="msg-oracle-label">
              <Sparkles :size="12" />
              占卜师正在解读...
            </div>
            <div class="msg-bubble bubble-oracle">
              <div class="typing-dots">
                <span class="typing-dot"></span>
                <span class="typing-dot"></span>
                <span class="typing-dot"></span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>

    <!-- 输入区 -->
    <div class="divination-input-area">
      <div class="divination-input-wrapper">
        <div class="input-row">
          <Sparkles :size="20" class="input-icon" />
          <textarea
            v-model="inputValue"
            @keydown.enter.prevent="handleSend"
            placeholder="向占卜师诉说你的困惑..."
            rows="1"
            class="divination-textarea"
          ></textarea>
          <button
            class="send-btn"
            :disabled="!inputValue.trim() || isTyping"
            :class="{ active: inputValue.trim() }"
            @click="handleSend"
            aria-label="发送消息"
            title="发送消息"
          >
            <Send :size="20" />
          </button>
        </div>
        <div class="suggestions no-scrollbar">
          <button
            v-for="s in role.suggestions"
            :key="s"
            class="suggestion-chip"
            @click="inputValue = s"
          >
            {{ s }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.divination-screen {
  width: 100%;
  height: 100vh;
  display: flex;
  flex-direction: column;
  position: relative;
  background: var(--surface);
  animation: fade-in 0.3s ease;
  overflow: hidden;
}

/* 星空背景 */
.starfield {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
}

.star {
  position: absolute;
  border-radius: 50%;
  background: #a78bfa;
  animation: twinkle ease-in-out infinite;
}

[data-theme="dark"] .star {
  background: #c4b5fd;
}

/* 顶栏 */
.divination-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 50;
  background: linear-gradient(135deg, #4c1d95, #6d28d9, #7c3aed);
  overflow: hidden;
}

[data-theme="dark"] .divination-header {
  background: linear-gradient(135deg, #1e0533, #2e1065, #4c1d95);
}

.header-glow {
  position: absolute;
  inset: 0;
  background: radial-gradient(ellipse at 30% 50%, rgba(167, 139, 250, 0.3) 0%, transparent 60%);
  pointer-events: none;
}

.divination-header-inner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 800px;
  margin: 0 auto;
  padding: 14px 24px;
  position: relative;
  z-index: 1;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.icon-btn {
  background: rgba(255, 255, 255, 0.15);
  border: none;
  cursor: pointer;
  color: #ffffff;
  padding: 6px;
  border-radius: 50%;
  display: flex;
  transition: background 0.2s;
}

.icon-btn:hover {
  background: rgba(255, 255, 255, 0.25);
}

.header-title-area {
  display: flex;
  align-items: center;
  gap: 10px;
}

.title-icon {
  color: #e9d5ff;
}

.header-title-area h1 {
  font-size: 18px;
  font-weight: 700;
  color: #ffffff;
  font-family: var(--font-headline);
}

.header-title-area p {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.7);
}

.header-orbs {
  display: flex;
  gap: 8px;
  align-items: center;
}

.orb-icon {
  color: rgba(255, 255, 255, 0.5);
}

/* 装饰 */
.divination-decor {
  position: fixed;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
  z-index: 1;
}

.decor-symbol {
  position: absolute;
}

/* 消息区 */
.divination-main {
  flex: 1;
  overflow: hidden;
  position: relative;
  padding-top: 76px;
  padding-bottom: 180px;
  z-index: 2;
}

.divination-scroll {
  height: 100%;
  overflow-y: auto;
  padding: 0 24px;
}

.divination-messages {
  max-width: 700px;
  margin: 0 auto;
  padding: 48px 0;
}

/* 占卜师介绍 */
.oracle-intro {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  margin-bottom: 48px;
}

.oracle-avatar-ring {
  width: 108px;
  height: 108px;
  border-radius: 50%;
  padding: 3px;
  background: linear-gradient(135deg, #a78bfa, #7c3aed, #4c1d95);
  margin-bottom: 16px;
  animation: glow-pulse 3s ease-in-out infinite;
}

.oracle-avatar {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  background: #1a0533;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  border: 3px solid var(--surface);
  color: #a78bfa;
}

[data-theme="dark"] .oracle-avatar {
  border-color: #1e0533;
  background: #0f0320;
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.oracle-intro h2 {
  font-size: 24px;
  font-weight: 700;
  color: var(--on-surface);
  font-family: var(--font-headline);
}

.oracle-badges {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}

.oracle-badge {
  padding: 4px 14px;
  border-radius: 50px;
  font-size: 11px;
  font-weight: 700;
  background: rgba(124, 58, 237, 0.12);
  color: #7c3aed;
}

[data-theme="dark"] .oracle-badge {
  background: rgba(124, 58, 237, 0.2);
  color: #a78bfa;
}

.oracle-desc {
  margin-top: 8px;
  font-size: 13px;
  color: var(--on-surface-variant);
  font-style: italic;
}

/* 消息 */
.message {
  display: flex;
  flex-direction: column;
  max-width: 85%;
  margin-bottom: 32px;
}

.msg-user {
  margin-left: auto;
  align-items: flex-end;
}

.msg-oracle {
  align-items: flex-start;
}

.msg-oracle-label {
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.1em;
  margin-left: 16px;
  margin-bottom: 4px;
  color: #7c3aed;
  display: flex;
  align-items: center;
  gap: 4px;
}

[data-theme="dark"] .msg-oracle-label {
  color: #a78bfa;
}

.msg-bubble {
  padding: 20px 24px;
  border-radius: 32px;
  line-height: 1.7;
  box-shadow: 0 8px 32px var(--shadow);
}

.bubble-user {
  background: linear-gradient(135deg, #6d28d9, #7c3aed);
  color: #ffffff;
  border-top-right-radius: 4px;
}

.bubble-oracle {
  background: var(--surface-container-lowest);
  color: var(--on-surface);
  border-top-left-radius: 4px;
  border: 1px solid rgba(124, 58, 237, 0.15);
}

[data-theme="dark"] .bubble-oracle {
  background: rgba(40, 20, 60, 0.95) !important;
  color: #f0ece4 !important;
  border: 1px solid rgba(167, 139, 250, 0.15) !important;
}

.msg-bubble p {
  font-size: 15px;
  white-space: pre-wrap;
}

.msg-time {
  margin-top: 8px;
  font-size: 10px;
  color: var(--outline);
  margin-inline: 16px;
}

/* 打字动画 */
.typing-dots {
  display: flex;
  gap: 4px;
}

.typing-dots span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #a78bfa;
  opacity: 0.5;
}

/* 输入区 */
.divination-input-area {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: 40;
}

.divination-input-wrapper {
  max-width: 700px;
  margin: 0 auto;
  padding: 0 16px 40px;
}

.input-row {
  display: flex;
  align-items: flex-end;
  gap: 8px;
  background: var(--surface-container-low);
  border-radius: 24px;
  padding: 8px 8px 8px 16px;
  border-bottom: 2px solid #7c3aed;
  transition: border-color 0.2s;
}

[data-theme="dark"] .input-row {
  background: rgba(30, 5, 51, 0.8);
  border-bottom-color: #6d28d9;
}

.input-icon {
  color: #7c3aed;
  flex-shrink: 0;
  margin-bottom: 8px;
}

[data-theme="dark"] .input-icon {
  color: #a78bfa;
}

.divination-textarea {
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

.divination-textarea::placeholder {
  color: var(--outline);
}

.send-btn {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  border: none;
  background: #d1d5db;
  color: #ffffff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: all 0.3s;
}

.send-btn.active {
  background: linear-gradient(135deg, #7c3aed, #a78bfa);
  box-shadow: 0 4px 16px rgba(124, 58, 237, 0.3);
}

.send-btn.active:hover {
  box-shadow: 0 6px 24px rgba(124, 58, 237, 0.4);
}

.send-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
  box-shadow: none;
}

.send-btn:active:not(:disabled) {
  transform: scale(0.9);
}

.suggestions {
  display: flex;
  gap: 8px;
  margin-top: 12px;
  overflow-x: auto;
  padding-bottom: 4px;
}

.suggestion-chip {
  white-space: nowrap;
  padding: 6px 16px;
  border-radius: 50px;
  border: 1px solid rgba(124, 58, 237, 0.2);
  background: rgba(124, 58, 237, 0.06);
  color: #7c3aed;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  font-family: var(--font-sans);
  transition: all 0.2s;
}

[data-theme="dark"] .suggestion-chip {
  border-color: rgba(167, 139, 250, 0.2);
  background: rgba(124, 58, 237, 0.1);
  color: #a78bfa;
}

.suggestion-chip:hover {
  background: rgba(124, 58, 237, 0.15);
  border-color: rgba(124, 58, 237, 0.4);
}

/* 移动端优化 */
@media (max-width: 768px) {
  .divination-main {
    padding-top: 72px;
    padding-bottom: 170px;
  }

  .divination-header-inner {
    padding: 12px 16px;
  }

  .header-title-area h1 {
    font-size: 16px;
  }

  .divination-scroll {
    padding: 0 16px;
  }

  .divination-messages {
    padding: 32px 0;
  }

  .oracle-avatar-ring {
    width: 88px;
    height: 88px;
  }

  .oracle-intro h2 {
    font-size: 20px;
  }

  .msg-bubble {
    padding: 16px 20px;
  }

  .msg-bubble p {
    font-size: 14px;
  }

  .header-orbs {
    display: none;
  }

  .decor-symbol {
    display: none;
  }
}
</style>
