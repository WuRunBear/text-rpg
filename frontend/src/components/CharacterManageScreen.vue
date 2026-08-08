<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { ArrowLeft, Plus, Pencil, Trash2, Loader2, User, Wand2 } from 'lucide-vue-next';
import type { CharacterCard } from '../types';
import { listCharacters, deleteCharacter } from '../services/characterService';
import { readCharacterTheme } from '../theme';

const emit = defineEmits<{
  back: [];
  create: [];
  edit: [id: string];
  importPrompt: [];
  toast: [msg: string, type: 'success' | 'error'];
}>();

const cards = ref<CharacterCard[]>([]);
const loading = ref(true);
const deleting = ref('');

async function load() {
  loading.value = true;
  try {
    cards.value = await listCharacters();
  } catch (err: any) {
    emit('toast', `加载角色卡失败：${err.message || '未知错误'}`, 'error');
  } finally {
    loading.value = false;
  }
}

onMounted(load);

async function handleDelete(card: CharacterCard) {
  if (!window.confirm(`确定删除角色「${card.name}」吗？\n注意：引用它的历史会话将无法继续对话。`)) return;
  deleting.value = card.id;
  try {
    await deleteCharacter(card.id);
    emit('toast', `已删除「${card.name}」`, 'success');
    await load();
  } catch (err: any) {
    emit('toast', `删除失败：${err.message || '未知错误'}`, 'error');
  } finally {
    deleting.value = '';
  }
}
</script>

<template>
  <main class="manage-screen parchment-grain">
    <header class="manage-header glass-vessel">
      <button class="icon-btn" @click="emit('back')" aria-label="返回" title="返回">
        <ArrowLeft :size="20" />
      </button>
      <span class="manage-title">角色卡管理</span>
    </header>

    <div class="manage-content">
      <div class="top-actions">
        <button class="create-btn" @click="emit('create')">
          <Plus :size="18" />
          <span>新建角色</span>
        </button>
        <button class="import-btn" @click="emit('importPrompt')">
          <Wand2 :size="18" />
          <span>从提示词导入</span>
        </button>
      </div>

      <div v-if="loading" class="empty-state">
        <Loader2 :size="32" class="spin" />
        <p>加载中...</p>
      </div>

      <div v-else-if="cards.length === 0" class="empty-state">
        <User :size="40" class="empty-icon" />
        <p>还没有角色卡</p>
        <span class="empty-hint">点击「新建角色」创建你的第一个角色</span>
      </div>

      <div v-else class="card-list">
        <div v-for="card in cards" :key="card.id" class="card-row glass-vessel">
          <div class="card-avatar" :style="{ background: readCharacterTheme(card).iconBg, color: readCharacterTheme(card).iconColor }">
            <img v-if="card.avatar_img" :src="card.avatar_img" :alt="card.name" class="avatar-img" />
            <User v-else :size="24" />
          </div>
          <div class="card-info">
            <div class="card-name-row">
              <span class="card-name">{{ card.name }}</span>
              <span v-for="tag in card.tags" :key="tag" class="card-tag">{{ tag }}</span>
            </div>
            <p class="card-desc">{{ card.description || '暂无描述' }}</p>
          </div>
          <div class="card-actions">
            <button class="action-btn" @click="emit('edit', card.id)" aria-label="编辑" title="编辑">
              <Pencil :size="18" />
            </button>
            <button class="action-btn danger" :disabled="deleting === card.id" @click="handleDelete(card)" aria-label="删除" title="删除">
              <Loader2 v-if="deleting === card.id" :size="18" class="spin" />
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

.top-actions { display: flex; gap: 12px; flex-wrap: wrap; }

.import-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px 24px;
  border-radius: 14px;
  border: 1px solid var(--color-primary);
  background: var(--color-primary-container);
  color: var(--color-primary);
  font-size: 14px;
  font-weight: 700;
  font-family: var(--font-sans);
  cursor: pointer;
  transition: all 0.2s;
}

.import-btn:hover { box-shadow: 0 4px 16px var(--shadow-lg); }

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
}

.card-avatar {
  width: 52px;
  height: 52px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  overflow: hidden;
}

.avatar-img { width: 100%; height: 100%; object-fit: cover; }

.card-info { flex: 1; min-width: 0; }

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
