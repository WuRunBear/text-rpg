<script setup lang="ts">
import { ref, nextTick, watch, onMounted } from 'vue';
import { ArrowLeft, Share, Send, PlusCircle, GraduationCap, Heart, Banknote, BookOpen, Sparkles, Coins, UserSearch, Bot, Loader2, User } from 'lucide-vue-next';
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
const exportEl = ref<HTMLDivElement | null>(null);
const exporting = ref(false);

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
    emit('toast', err.message || '请求失败', 'error');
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
    link.download = `灵境对谈-${props.role.name}-${new Date().toISOString().slice(0, 10)}.png`;
    link.href = canvas.toDataURL('image/png');
    link.click();
    emit('toast', '导出成功！', 'success');
  } catch (err: any) {
    emit('toast', '导出失败：' + err.message, 'error');
  } finally {
    exporting.value = false;
  }
}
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
            <h1>{{ role.name }}<span v-if="role.id === 'elonmusk'" class="chinese-name-header"> (埃隆·马斯克)</span></h1>
            <p>{{ role.badge }}</p>
          </div>
        </div>
        <button class="export-btn" @click="handleExport" :disabled="exporting || messages.length === 0"
          :style="{ background: role.theme.primaryColor }">
          <Share v-if="!exporting" :size="16" />
          <Loader2 v-else :size="16" class="spin" />
          <span>导出</span>
        </button>
      </div>
    </header>

    <!-- 浮动装饰 -->
    <div class="chat-decor">
      <div class="decor-icon float-icon" style="top: 160px; left: 40px; transform: rotate(12deg);">
        <GraduationCap v-if="role.id === 'zhangxuefeng'" :size="120" :color="role.theme.iconColor" />
        <Heart v-else-if="role.id === 'tongjincheng'" :size="120" :color="role.theme.iconColor" />
        <Banknote v-else-if="role.id === 'elonmusk'" :size="120" :color="role.theme.iconColor" />
        <UserSearch v-else :size="120" :color="role.theme.iconColor" />
      </div>
      <div class="decor-icon float-icon" style="bottom: 200px; right: 40px; transform: rotate(-12deg);">
        <BookOpen v-if="role.id === 'zhangxuefeng'" :size="160" :color="role.theme.iconColor" />
        <Sparkles v-else-if="role.id === 'tongjincheng'" :size="160" :color="role.theme.iconColor" />
        <Coins v-else-if="role.id === 'elonmusk'" :size="160" :color="role.theme.iconColor" />
        <Bot v-else :size="160" :color="role.theme.iconColor" />
      </div>
    </div>

    <!-- 消息区 -->
    <main class="chat-main">
      <div ref="scrollEl" class="chat-scroll">
        <div class="chat-messages">
          <!-- 角色介绍 -->
          <div class="role-intro">
            <div class="role-intro-avatar" :style="{ background: role.theme.iconBg, color: role.theme.iconColor }">
              <img v-if="role.avatarImg" :src="role.avatarImg" :alt="role.name" class="avatar-img" />
              <User v-else :size="32" />
            </div>
            <h2>{{ role.name }}<span v-if="role.id === 'elonmusk'" class="chinese-name-intro"> (埃隆·马斯克)</span></h2>
            <div class="role-badges">
              <span class="badge" :style="{ background: role.theme.iconBg, color: role.theme.iconColor }">{{ role.badge }}</span>
            </div>
          </div>

          <!-- 消息列表 -->
          <div
            v-for="msg in messages"
            :key="msg.id"
            class="message message-animate"
            :class="msg.role === 'user' ? 'msg-user' : 'msg-assistant'"
          >
            <div v-if="msg.role === 'assistant'" class="msg-label" :style="{ color: role.theme.iconColor }">
              {{ role.name }}<span v-if="role.id === 'elonmusk'" class="chinese-name-label"> (埃隆·马斯克)</span>
            </div>
            <div
              class="msg-bubble"
              :class="msg.role === 'user' ? 'bubble-user' : 'bubble-ai'"
              :style="msg.role === 'user'
                ? { background: role.theme.bubbleUserBg, color: role.theme.bubbleUserText }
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
            <div class="msg-label" :style="{ color: role.theme.iconColor }">{{ role.name }}<span v-if="role.id === 'elonmusk'" class="chinese-name-label"> (埃隆·马斯克)</span>正在输入...</div>
            <div class="msg-bubble bubble-ai">
              <div class="typing-dots">
                <span class="typing-dot" :style="{ background: role.theme.iconColor + '66' }"></span>
                <span class="typing-dot" :style="{ background: role.theme.iconColor + '66' }"></span>
                <span class="typing-dot" :style="{ background: role.theme.iconColor + '66' }"></span>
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
          <button class="plus-btn" aria-label="添加附件" title="添加附件">
            <PlusCircle :size="24" />
          </button>
          <textarea
            v-model="inputValue"
            @keydown.enter.prevent="handleSend"
            :placeholder="`和${role.name}对话...`"
            rows="1"
            class="chat-textarea"
          ></textarea>
          <button
            class="send-btn"
            :disabled="!inputValue.trim() || isTyping"
            :style="{ background: inputValue.trim() ? role.theme.primaryColor : '' }"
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

    <!-- 隐藏导出容器 -->
    <div ref="exportEl" class="export-container">
      <div class="export-content">
        <div class="export-header">
          <div class="export-avatar" :style="{ background: role.theme.iconBg }">
            <User :size="28" :color="role.theme.iconColor" />
          </div>
          <div>
            <h2>灵境对谈 · {{ role.name }}</h2>
            <p>{{ role.title }} · 导出时间：{{ new Date().toLocaleString() }}</p>
          </div>
        </div>
        <div v-for="msg in messages" :key="msg.id" class="export-msg" :style="{ alignItems: msg.role === 'user' ? 'flex-end' : 'flex-start' }">
          <span v-if="msg.role === 'assistant'" class="export-label" :style="{ color: role.theme.iconColor }">{{ role.name }}</span>
          <div
            class="export-bubble"
            :style="{
              background: msg.role === 'user' ? role.theme.bubbleUserBg : role.theme.bubbleAiBg,
              color: msg.role === 'user' ? '#fff' : '#1a1612',
              border: msg.role === 'assistant' ? `1px solid ${role.theme.bubbleAiBorder}` : 'none',
              borderRadius: msg.role === 'user' ? '32px 32px 4px 32px' : '32px 32px 32px 4px',
            }"
          >{{ msg.content }}</div>
          <span class="export-time">{{ timeStr(msg.timestamp) }}</span>
        </div>
        <div class="export-footer">由灵境对谈生成 · {{ new Date().getFullYear() }}</div>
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

/* 顶栏 */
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
.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}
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

/* 深色模式下返回按钮样式 */
[data-theme="dark"] .icon-btn {
  color: #ffffff;
}
.icon-btn:hover { background: var(--outline-variant); }
.header-role-info h1 {
  font-size: 18px;
  font-weight: 700;
  color: var(--on-surface);
}

.chinese-name-header {
  font-size: 14px;
  font-weight: 400;
  color: var(--on-surface-variant);
  margin-left: 4px;
}

.chinese-name-intro {
  font-size: 16px;
  font-weight: 400;
  color: var(--on-surface-variant);
  margin-left: 4px;
}

.chinese-name-label {
  font-size: 10px;
  font-weight: 400;
  opacity: 0.7;
}
.header-role-info p {
  font-size: 11px;
  color: var(--on-surface-variant);
}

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

/* 深色模式下导出按钮样式 */
[data-theme="dark"] .export-btn {
  color: #ffffff;
}
.export-btn:hover { box-shadow: 0 4px 16px var(--shadow-lg); }
.export-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.spin { animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

/* 装饰 */
.chat-decor {
  position: fixed;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
  opacity: 0.05;
}
.decor-icon { position: absolute; }

/* 消息区 */
.chat-main {
  flex: 1;
  overflow: hidden;
  position: relative;
  padding-top: 80px;
  padding-bottom: 180px;
}
.chat-scroll {
  height: 100%;
  overflow-y: auto;
  padding: 0 24px;
}
.chat-messages {
  max-width: 700px;
  margin: 0 auto;
  padding: 48px 0;
}

/* 角色介绍 */
.role-intro {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  margin-bottom: 48px;
}
.role-intro-avatar {
  width: 96px;
  height: 96px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16px;
  border: 4px solid var(--surface-container-lowest);
  box-shadow: 0 8px 32px var(--shadow);
  overflow: hidden;
}

[data-theme="dark"] .role-intro-avatar {
  border-color: rgba(255, 255, 255, 0.15);
}
.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.role-intro h2 {
  font-size: 24px;
  font-weight: 700;
  color: var(--on-surface);
}
.role-badges {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}
.badge {
  padding: 4px 12px;
  border-radius: 50px;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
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
.msg-assistant {
  align-items: flex-start;
}
.msg-label {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  margin-left: 16px;
  margin-bottom: 4px;
}
.msg-bubble {
  padding: 20px 24px;
  border-radius: 32px;
  line-height: 1.7;
  box-shadow: 0 8px 32px var(--shadow);
}
.bubble-user {
  background: var(--primary);
  color: var(--on-primary);
  border-top-right-radius: 4px;
}
.bubble-ai {
  background: var(--surface-container-lowest);
  color: var(--on-surface);
  border-top-left-radius: 4px;
  border: 1px solid var(--outline-variant);
}

/* 深色模式下AI对话框样式 */
[data-theme="dark"] .bubble-ai {
  background: rgba(40, 40, 50, 0.95) !important;
  color: #f0ece4 !important;
  border: 1px solid rgba(255, 255, 255, 0.12) !important;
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
  background: var(--outline);
}

/* 输入区 */
.chat-input-area {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: 40;
}
.chat-input-wrapper {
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
  border-bottom: 2px solid var(--primary);
  border-bottom-color: var(--primary);
  transition: border-color 0.2s;
}
.input-row:focus-within {
  border-bottom-color: var(--primary);
}
.plus-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--outline);
  padding: 4px;
  display: flex;
  flex-shrink: 0;
  margin-bottom: 4px;
}
.plus-btn:hover { color: var(--primary); }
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
  border: 1px solid var(--outline-variant);
  background: var(--surface-container-lowest);
  color: var(--on-surface-variant);
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  font-family: var(--font-sans);
  transition: all 0.2s;
}
.suggestion-chip:hover {
  background: var(--primary-container);
  color: var(--on-surface);
}

/* 导出容器 */
.export-container {
  position: fixed;
  left: -9999px;
  top: 0;
  width: 800px;
  padding: 40px;
  background: #faf9f7;
}
.export-content { font-family: 'Inter', sans-serif; }
.export-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 32px;
  padding-bottom: 20px;
  border-bottom: 2px solid #e8e4dd;
}
.export-avatar {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}
.export-header h2 { font-size: 24px; font-weight: 800; margin: 0; color: #1a1612; }
.export-header p { font-size: 14px; color: #5c5549; margin: 4px 0 0; }
.export-msg {
  display: flex;
  flex-direction: column;
  margin-bottom: 16px;
  max-width: 100%;
}
.export-label {
  font-size: 12px;
  font-weight: 700;
  margin-left: 16px;
  margin-bottom: 4px;
  text-transform: uppercase;
  letter-spacing: 0.1em;
}
.export-bubble {
  padding: 14px 18px;
  max-width: 80%;
  font-size: 15px;
  line-height: 1.6;
}
.export-time { font-size: 11px; color: #8c8578; margin-top: 4px; margin-inline: 16px; }
.export-footer {
  margin-top: 32px;
  padding-top: 16px;
  border-top: 1px solid #e8e4dd;
  text-align: center;
  font-size: 12px;
  color: #8c8578;
}
</style>
