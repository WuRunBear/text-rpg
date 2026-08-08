<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { ArrowLeft, Loader2, Plus, Trash2, MessageSquare, User, Save } from 'lucide-vue-next';
import type { Session, SessionSummary } from '../types';
import { listSessions, getSession, updateSession } from '../services/sessionService';

const emit = defineEmits<{
  back: [];
  toast: [msg: string, type: 'success' | 'error'];
}>();

const MACRO_HINT = '{{var:key}}';

type VarRow = { key: string; value: string };

const sessions = ref<SessionSummary[]>([]);
const selectedId = ref('');
const selectedName = ref('');
const rows = ref<VarRow[]>([]);
const loading = ref(true);
const loadingVars = ref(false);
const saving = ref(false);

onMounted(async () => {
  loading.value = true;
  try {
    sessions.value = await listSessions();
  } catch (err: any) {
    emit('toast', `加载会话失败：${err.message || '未知错误'}`, 'error');
  } finally {
    loading.value = false;
  }
});

async function selectSession(sessionId: string, name: string) {
  selectedId.value = sessionId;
  selectedName.value = name;
  loadingVars.value = true;
  rows.value = [];
  try {
    const session: Session = await getSession(sessionId);
    const vars = session.variables ?? {};
    rows.value = Object.entries(vars).map(([k, v]) => ({ key: k, value: v }));
    if (rows.value.length === 0) rows.value.push({ key: '', value: '' });
  } catch (err: any) {
    emit('toast', `加载会话变量失败：${err.message || '未知错误'}`, 'error');
  } finally {
    loadingVars.value = false;
  }
}

function addRow() {
  rows.value.push({ key: '', value: '' });
}

function removeRow(index: number) {
  rows.value.splice(index, 1);
}

async function handleSave() {
  if (!selectedId.value) return;
  saving.value = true;
  const variables: Record<string, string> = {};
  for (const row of rows.value) {
    const key = row.key.trim();
    if (!key) continue;
    variables[key] = row.value;
  }
  try {
    await updateSession(selectedId.value, { variables });
    emit('toast', '会话变量已保存', 'success');
  } catch (err: any) {
    emit('toast', `保存失败：${err.message || '未知错误'}`, 'error');
  } finally {
    saving.value = false;
  }
}
</script>

<template>
  <main class="var-screen parchment-grain">
    <header class="var-header glass-vessel">
      <button class="icon-btn" @click="emit('back')" aria-label="返回" title="返回">
        <ArrowLeft :size="20" />
      </button>
      <span class="var-title">会话变量</span>
    </header>

    <div class="var-content">
      <p class="var-desc">会话变量以 {{ MACRO_HINT }} 渲染进对应会话的上下文，无值时渲染为空串。聊天页也可直接编辑当前会话的变量。</p>

      <div v-if="loading" class="empty-state">
        <Loader2 :size="32" class="spin" />
        <p>加载中...</p>
      </div>

      <div v-else-if="sessions.length === 0" class="empty-state">
        <MessageSquare :size="40" class="empty-icon" />
        <p>还没有会话</p>
      </div>

      <template v-else>
        <div class="session-list">
          <button
            v-for="s in sessions"
            :key="s.id"
            class="session-item"
            :class="{ active: selectedId === s.id }"
            @click="selectSession(s.id, s.role_name)"
          >
            <User :size="16" class="session-icon" />
            <div class="session-info">
              <span class="session-name">{{ s.role_name || s.character_id || s.id }}</span>
              <span class="session-time">{{ new Date(s.updated_at).toLocaleString() }}</span>
            </div>
          </button>
        </div>

        <div v-if="selectedId" class="var-panel glass-vessel">
          <div class="var-panel-header">
            <span class="var-panel-title">变量 · {{ selectedName }}</span>
            <button class="add-btn" @click="addRow">
              <Plus :size="16" />
              <span>添加变量</span>
            </button>
          </div>

          <div v-if="loadingVars" class="empty-state small">
            <Loader2 :size="24" class="spin" />
          </div>

          <div v-else class="var-rows">
            <div v-for="(row, i) in rows" :key="i" class="var-row">
              <input v-model="row.key" type="text" placeholder="变量名" class="var-key-input" />
              <input v-model="row.value" type="text" placeholder="变量值" class="var-value-input" />
              <button class="del-btn" @click="removeRow(i)" aria-label="删除" title="删除">
                <Trash2 :size="16" />
              </button>
            </div>
          </div>

          <button class="save-btn" :disabled="saving" @click="handleSave">
            <Loader2 v-if="saving" :size="16" class="spin" />
            <Save v-else :size="16" />
            <span>{{ saving ? '保存中...' : '保存变量' }}</span>
          </button>
        </div>
      </template>
    </div>
  </main>
</template>

<style scoped>
.var-screen {
  width: 100%;
  min-height: 100vh;
  background: var(--color-background);
}

.var-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 50;
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  border-bottom: 1px solid var(--color-outline-variant);
}

.icon-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--color-on-surface);
  padding: 8px;
  border-radius: 50%;
  display: flex;
  transition: background 0.2s;
}

.icon-btn:hover { background: var(--color-outline-variant); }

.var-title {
  font-family: var(--font-headline);
  font-size: 20px;
  font-weight: 600;
  color: var(--color-on-surface);
}

.var-content {
  max-width: 720px;
  margin: 0 auto;
  padding: 80px 20px 48px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.var-desc { font-size: 13px; color: var(--color-on-surface-variant); line-height: 1.6; }

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 48px 0;
  color: var(--color-on-surface-variant);
  text-align: center;
}

.empty-state.small { padding: 24px 0; }
.empty-icon { color: var(--color-outline); }
.spin { animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

.session-list { display: flex; flex-direction: column; gap: 8px; }

.session-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-radius: 12px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-lowest);
  cursor: pointer;
  text-align: left;
  font: inherit;
  transition: all 0.2s;
}

.session-item:hover { border-color: var(--color-primary); }
.session-item.active {
  border-color: var(--color-primary);
  background: var(--color-primary-container);
}

.session-icon { color: var(--color-primary); flex-shrink: 0; }

.session-info { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.session-name { font-size: 14px; font-weight: 600; color: var(--color-on-surface); }
.session-time { font-size: 11px; color: var(--color-on-surface-variant); }

.var-panel {
  border: 1px solid var(--color-outline-variant);
  border-radius: 16px;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.var-panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.var-panel-title { font-size: 14px; font-weight: 700; color: var(--color-on-surface); }

.add-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border-radius: 50px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-low);
  color: var(--color-primary);
  font-size: 13px;
  font-weight: 600;
  font-family: var(--font-sans);
  cursor: pointer;
  transition: all 0.2s;
}

.add-btn:hover { border-color: var(--color-primary); }

.var-rows { display: flex; flex-direction: column; gap: 8px; }

.var-row { display: flex; gap: 8px; }

.var-key-input,
.var-value-input {
  flex: 1;
  padding: 10px 14px;
  border-radius: 10px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-lowest);
  font-size: 14px;
  color: var(--color-on-surface);
  font-family: var(--font-sans);
  outline: none;
  transition: border-color 0.2s;
}

.var-key-input { flex: 0 0 38%; }
.var-key-input:focus,
.var-value-input:focus { border-color: var(--color-primary); }

.del-btn {
  width: 38px;
  border-radius: 10px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-low);
  color: var(--color-on-surface-variant);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  flex-shrink: 0;
}

.del-btn:hover { color: #dc2626; border-color: #dc2626; }

.save-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px 24px;
  border-radius: 12px;
  border: none;
  background: var(--color-primary);
  color: #fff;
  font-size: 14px;
  font-weight: 700;
  font-family: var(--font-sans);
  cursor: pointer;
  transition: all 0.2s;
}

.save-btn:hover { box-shadow: 0 4px 16px var(--shadow-lg); }
.save-btn:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
