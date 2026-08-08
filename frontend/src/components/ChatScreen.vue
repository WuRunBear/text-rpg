<script setup lang="ts">
import { ref, computed, nextTick, watch, onMounted } from 'vue';
import { ArrowLeft, Share, Send, PlusCircle, Loader2, User, X, Plus, Trash2, Save, SlidersHorizontal } from 'lucide-vue-next';
import type { CharacterCard, Message, SessionMessage, ChatTheme } from '../types';
import { chat } from '../services/llmService';
import { createSession, getSession, updateSession } from '../services/sessionService';
import { readCharacterTheme, readCharacterSuggestions } from '../theme';

const props = defineProps<{
  character: CharacterCard;
}>();

const emit = defineEmits<{
  back: [];
  toast: [msg: string, type: 'success' | 'error'];
}>();

const SESSION_KEY = (characterId: string) => `ai-roleplay-session-${characterId}`;

const theme: ChatTheme = readCharacterTheme(props.character);
const suggestions = readCharacterSuggestions(props.character);

const messages = ref<Message[]>([]);
const inputValue = ref('');
const isTyping = ref(false);
const sessionId = ref('');
const scrollEl = ref<HTMLDivElement | null>(null);
const exportEl = ref<HTMLDivElement | null>(null);
const exporting = ref(false);

const varOpen = ref(false);
const varRows = ref<{ key: string; value: string }[]>([]);
const varSaving = ref(false);

const charName = computed(() => props.character.name);
const charBadge = computed(() => props.character.tags[0] || '角色');
const charAvatar = computed(() => props.character.avatar_img);

const VAR_HINT = '{{var:key}}';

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
  localStorage.setItem(SESSION_KEY(props.character.id), id);
}

function loadVariables(session: { variables: Record<string, string> }) {
  const vars = session.variables ?? {};
  varRows.value = Object.entries(vars).map(([k, v]) => ({ key: k, value: v }));
}

async function createNewSession(): Promise<void> {
  const session = await createSession(props.character.id);
  persistSessionId(session.id);
  messages.value = session.messages.map(toLocalMessage);
  loadVariables(session);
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
  const savedId = localStorage.getItem(SESSION_KEY(props.character.id));
  if (savedId) {
    try {
      const session = await getSession(savedId);
      persistSessionId(session.id);
      messages.value = session.messages.map(toLocalMessage);
      loadVariables(session);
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
    const response = await chat(sessionId.value, userInput);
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
    link.download = `灵境对谈-${charName.value}-${new Date().toISOString().slice(0, 10)}.png`;
    link.href = canvas.toDataURL('image/png');
    link.click();
    emit('toast', '导出成功！', 'success');
  } catch (err: any) {
    emit('toast', '导出失败：' + err.message, 'error');
  } finally {
    exporting.value = false;
  }
}

function openVars() {
  varOpen.value = true;
}

function closeVars() {
  varOpen.value = false;
}

function addVarRow() {
  varRows.value.push({ key: '', value: '' });
}

function removeVarRow(index: number) {
  varRows.value.splice(index, 1);
}

async function saveVars() {
  if (!sessionId.value || varSaving.value) return;
  varSaving.value = true;
  const variables: Record<string, string> = {};
  for (const row of varRows.value) {
    const key = row.key.trim();
    if (!key) continue;
    variables[key] = row.value;
  }
  try {
    await updateSession(sessionId.value, { variables });
    emit('toast', '会话变量已保存', 'success');
    closeVars();
  } catch (err: any) {
    emit('toast', `变量保存失败：${err.message || '未知错误'}`, 'error');
  } finally {
    varSaving.value = false;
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
            <h1>{{ charName }}</h1>
            <p>{{ charBadge }}</p>
          </div>
        </div>
        <div class="header-right">
          <button class="vars-btn" @click="openVars" aria-label="会话变量" title="会话变量">
            <SlidersHorizontal :size="18" />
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
          <!-- 角色介绍 -->
          <div class="role-intro">
            <div class="role-intro-avatar" :style="{ background: theme.iconBg, color: theme.iconColor }">
              <img v-if="charAvatar" :src="charAvatar" :alt="charName" class="avatar-img" />
              <User v-else :size="32" />
            </div>
            <h2>{{ charName }}</h2>
            <div class="role-badges">
              <span class="badge" :style="{ background: theme.iconBg, color: theme.iconColor }">{{ charBadge }}</span>
            </div>
          </div>

          <!-- 消息列表 -->
          <div
            v-for="msg in messages"
            :key="msg.id"
            class="message message-animate"
            :class="msg.role === 'user' ? 'msg-user' : 'msg-assistant'"
          >
            <div v-if="msg.role === 'assistant'" class="msg-label" :style="{ color: theme.iconColor }">
              {{ charName }}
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
            <div class="msg-label" :style="{ color: theme.iconColor }">{{ charName }}正在输入...</div>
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
          <button class="plus-btn" aria-label="添加附件" title="添加附件">
            <PlusCircle :size="24" />
          </button>
          <textarea
            v-model="inputValue"
            @keydown.enter.prevent="handleSend"
            :placeholder="`和${charName}对话...`"
            rows="1"
            class="chat-textarea"
          ></textarea>
          <button
            class="send-btn"
            :disabled="!inputValue.trim() || isTyping"
            :style="{ background: inputValue.trim() ? theme.primaryColor : '' }"
            @click="handleSend"
            aria-label="发送消息"
            title="发送消息"
          >
            <Send :size="20" />
          </button>
        </div>
        <div v-if="suggestions.length" class="suggestions no-scrollbar">
          <button
            v-for="s in suggestions"
            :key="s"
            class="suggestion-chip"
            @click="inputValue = s"
          >
            {{ s }}
          </button>
        </div>
      </div>
    </div>

    <!-- 变量抽屉 -->
    <Transition name="drawer">
      <div v-if="varOpen" class="var-overlay" @click.self="closeVars">
        <div class="var-drawer glass-panel">
          <div class="var-drawer-header">
            <span class="var-drawer-title">会话变量</span>
            <button class="icon-btn" @click="closeVars" aria-label="关闭" title="关闭">
              <X :size="20" />
            </button>
          </div>
          <p class="var-drawer-hint">以 {{ VAR_HINT }} 渲染进上下文，无值渲染为空串。</p>
          <div class="var-rows">
            <div v-for="(row, i) in varRows" :key="i" class="var-row">
              <input v-model="row.key" type="text" placeholder="变量名" class="var-key-input" />
              <input v-model="row.value" type="text" placeholder="变量值" class="var-value-input" />
              <button class="del-btn" @click="removeVarRow(i)" aria-label="删除" title="删除">
                <Trash2 :size="16" />
              </button>
            </div>
          </div>
          <button class="add-var-btn" @click="addVarRow">
            <Plus :size="16" />
            <span>添加变量</span>
          </button>
          <button class="var-save-btn" :disabled="varSaving" @click="saveVars">
            <Loader2 v-if="varSaving" :size="16" class="spin" />
            <Save v-else :size="16" />
            <span>{{ varSaving ? '保存中...' : '保存变量' }}</span>
          </button>
        </div>
      </div>
    </Transition>

    <!-- 隐藏导出容器 -->
    <div ref="exportEl" class="export-container">
      <div class="export-content">
        <div class="export-header">
          <div class="export-avatar" :style="{ background: theme.iconBg }">
            <img v-if="charAvatar" :src="charAvatar" :alt="charName" class="avatar-img" />
            <User v-else :size="28" :color="theme.iconColor" />
          </div>
          <div>
            <h2>灵境对谈 · {{ charName }}</h2>
            <p>{{ charBadge }} · 导出时间：{{ new Date().toLocaleString() }}</p>
          </div>
        </div>
        <div v-for="msg in messages" :key="msg.id" class="export-msg" :style="{ alignItems: msg.role === 'user' ? 'flex-end' : 'flex-start' }">
          <span v-if="msg.role === 'assistant'" class="export-label" :style="{ color: theme.iconColor }">{{ charName }}</span>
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
.header-right {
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
.header-role-info p {
  font-size: 11px;
  color: var(--on-surface-variant);
}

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

/* 深色模式下导出按钮样式 */
[data-theme="dark"] .export-btn {
  color: #ffffff;
}
.export-btn:hover { box-shadow: 0 4px 16px var(--shadow-lg); }
.export-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.spin { animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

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

/* 变量抽屉 */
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
}
.var-drawer-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.var-drawer-title {
  font-family: var(--font-headline);
  font-size: 18px;
  font-weight: 700;
  color: var(--on-surface);
}
.var-drawer-hint {
  font-size: 12px;
  color: var(--on-surface-variant);
  line-height: 1.6;
}
.var-rows {
  display: flex;
  flex-direction: column;
  gap: 8px;
  flex: 1;
  overflow-y: auto;
}
.var-row { display: flex; gap: 8px; }
.var-key-input,
.var-value-input {
  flex: 1;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--outline-variant);
  background: var(--surface-container-lowest);
  font-size: 14px;
  color: var(--on-surface);
  font-family: var(--font-sans);
  outline: none;
  transition: border-color 0.2s;
}
.var-key-input { flex: 0 0 38%; }
.var-key-input:focus,
.var-value-input:focus { border-color: var(--primary); }
.del-btn {
  width: 38px;
  border-radius: 10px;
  border: 1px solid var(--outline-variant);
  background: var(--surface-container-low);
  color: var(--on-surface-variant);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  flex-shrink: 0;
}
.del-btn:hover { color: #dc2626; border-color: #dc2626; }
.add-var-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 10px;
  border-radius: 10px;
  border: 1px dashed var(--outline-variant);
  background: none;
  color: var(--primary);
  font-size: 13px;
  font-weight: 600;
  font-family: var(--font-sans);
  cursor: pointer;
  transition: all 0.2s;
}
.add-var-btn:hover { border-color: var(--primary); }
.var-save-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px;
  border-radius: 12px;
  border: none;
  background: var(--primary);
  color: var(--on-primary);
  font-size: 14px;
  font-weight: 700;
  font-family: var(--font-sans);
  cursor: pointer;
  transition: all 0.2s;
}
.var-save-btn:hover { box-shadow: 0 4px 16px var(--shadow-lg); }
.var-save-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.drawer-enter-active,
.drawer-leave-active {
  transition: opacity 0.25s ease;
}
.drawer-enter-active .var-drawer,
.drawer-leave-active .var-drawer {
  transition: transform 0.25s ease;
}
.drawer-enter-from,
.drawer-leave-to {
  opacity: 0;
}
.drawer-enter-from .var-drawer,
.drawer-leave-to .var-drawer {
  transform: translateX(100%);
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
  overflow: hidden;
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
