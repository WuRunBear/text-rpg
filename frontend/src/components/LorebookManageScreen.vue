<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { ArrowLeft, Plus, Pencil, Trash2, Loader2, BookOpen } from 'lucide-vue-next';
import type { LorebookEntry } from '../types';
import { listLorebook, updateLorebookEntry, deleteLorebookEntry } from '../services/lorebookService';

const emit = defineEmits<{
  back: [];
  create: [];
  edit: [id: string];
  toast: [msg: string, type: 'success' | 'error'];
}>();

const entries = ref<LorebookEntry[]>([]);
const loading = ref(true);
const busy = ref('');

async function load() {
  loading.value = true;
  try {
    entries.value = await listLorebook();
  } catch (err: any) {
    emit('toast', `加载世界书失败：${err.message || '未知错误'}`, 'error');
  } finally {
    loading.value = false;
  }
}

onMounted(load);

async function toggleEnabled(entry: LorebookEntry) {
  busy.value = entry.id;
  try {
    const updated = await updateLorebookEntry(entry.id, { enabled: !entry.enabled });
    const idx = entries.value.findIndex((e) => e.id === entry.id);
    if (idx >= 0) entries.value[idx] = updated;
  } catch (err: any) {
    emit('toast', `更新失败：${err.message || '未知错误'}`, 'error');
  } finally {
    busy.value = '';
  }
}

async function handleDelete(entry: LorebookEntry) {
  if (!window.confirm(`确定删除世界书条目「${entry.name || entry.id}」吗？`)) return;
  busy.value = entry.id;
  try {
    await deleteLorebookEntry(entry.id);
    emit('toast', '条目已删除', 'success');
    await load();
  } catch (err: any) {
    emit('toast', `删除失败：${err.message || '未知错误'}`, 'error');
  } finally {
    busy.value = '';
  }
}
</script>

<template>
  <main class="manage-screen parchment-grain">
    <header class="manage-header glass-vessel">
      <button class="icon-btn" @click="emit('back')" aria-label="返回" title="返回">
        <ArrowLeft :size="20" />
      </button>
      <span class="manage-title">世界书管理</span>
    </header>

    <div class="manage-content">
      <button class="create-btn" @click="emit('create')">
        <Plus :size="18" />
        <span>新建条目</span>
      </button>

      <div v-if="loading" class="empty-state">
        <Loader2 :size="32" class="spin" />
        <p>加载中...</p>
      </div>

      <div v-else-if="entries.length === 0" class="empty-state">
        <BookOpen :size="40" class="empty-icon" />
        <p>还没有世界书条目</p>
        <span class="empty-hint">关键词命中时会自动注入对应内容到上下文</span>
      </div>

      <div v-else class="card-list">
        <div v-for="entry in entries" :key="entry.id" class="card-row glass-vessel" :class="{ disabled: !entry.enabled }">
          <div class="entry-main">
            <div class="card-name-row">
              <span class="card-name">{{ entry.name || entry.id }}</span>
              <span v-if="entry.constant" class="card-tag">常驻</span>
              <span v-if="entry.selective" class="card-tag">选择性</span>
              <span class="card-tag pos">{{ entry.position === 'before_char' ? '前置' : '后置' }}</span>
              <span class="card-tag key-num">{{ entry.keys.length }} 个关键词</span>
            </div>
            <p class="card-desc">{{ entry.content || '无内容' }}</p>
          </div>
          <label class="switch" :title="entry.enabled ? '点击停用' : '点击启用'">
            <input
              type="checkbox"
              :checked="entry.enabled"
              :disabled="busy === entry.id"
              @change="toggleEnabled(entry)"
            />
            <span class="slider"></span>
          </label>
          <div class="card-actions">
            <button class="action-btn" @click="emit('edit', entry.id)" aria-label="编辑" title="编辑">
              <Pencil :size="18" />
            </button>
            <button class="action-btn danger" :disabled="busy === entry.id" @click="handleDelete(entry)" aria-label="删除" title="删除">
              <Loader2 v-if="busy === entry.id" :size="18" class="spin" />
              <Trash2 v-else :size="18" />
            </button>
          </div>
        </div>
      </div>
    </div>
  </main>
</template>

<style scoped>
.manage-screen {
  width: 100%;
  min-height: 100vh;
  background: var(--color-background);
}

.manage-header {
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

.manage-title {
  font-family: var(--font-headline);
  font-size: 20px;
  font-weight: 600;
  color: var(--color-on-surface);
}

.manage-content {
  max-width: 720px;
  margin: 0 auto;
  padding: 80px 20px 48px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.create-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px 24px;
  border-radius: 14px;
  border: none;
  background: var(--color-primary);
  color: #fff;
  font-size: 14px;
  font-weight: 700;
  font-family: var(--font-sans);
  cursor: pointer;
  transition: all 0.2s;
}

.create-btn:hover { box-shadow: 0 4px 16px var(--shadow-lg); }

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 48px 0;
  color: var(--color-on-surface-variant);
  text-align: center;
}

.empty-icon { color: var(--color-outline); }
.empty-hint { font-size: 12px; color: var(--color-outline); }
.spin { animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

.card-list { display: flex; flex-direction: column; gap: 12px; }

.card-row {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  border-radius: 16px;
  border: 1px solid var(--color-outline-variant);
  transition: opacity 0.2s;
}

.card-row.disabled { opacity: 0.55; }

.entry-main { flex: 1; min-width: 0; }

.card-name-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.card-name { font-size: 16px; font-weight: 700; color: var(--color-on-surface); }

.card-tag {
  padding: 2px 10px;
  border-radius: 50px;
  background: var(--color-secondary-container);
  color: var(--color-secondary);
  font-size: 11px;
  font-weight: 600;
}

.card-tag.pos { background: var(--color-primary-container); color: var(--color-primary); }
.card-tag.key-num { background: transparent; border: 1px solid var(--color-outline-variant); }

.card-desc {
  margin-top: 4px;
  font-size: 13px;
  color: var(--color-on-surface-variant);
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.switch { position: relative; display: inline-block; width: 42px; height: 24px; flex-shrink: 0; }
.switch input { opacity: 0; width: 0; height: 0; }
.slider {
  position: absolute;
  inset: 0;
  border-radius: 50px;
  background: var(--color-outline-variant);
  cursor: pointer;
  transition: background 0.2s;
}
.slider::before {
  content: '';
  position: absolute;
  width: 18px;
  height: 18px;
  left: 3px;
  top: 3px;
  border-radius: 50%;
  background: #fff;
  transition: transform 0.2s;
}
.switch input:checked + .slider { background: var(--color-primary); }
.switch input:checked + .slider::before { transform: translateX(18px); }
.switch input:disabled + .slider { opacity: 0.5; cursor: not-allowed; }

.card-actions { display: flex; gap: 8px; flex-shrink: 0; }

.action-btn {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-low);
  color: var(--color-on-surface-variant);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.action-btn:hover { color: var(--color-primary); border-color: var(--color-primary); }
.action-btn.danger:hover { color: #dc2626; border-color: #dc2626; }
.action-btn:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
