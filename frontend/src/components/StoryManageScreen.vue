<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { ArrowLeft, Plus, Pencil, Trash2, Loader2, BookOpen } from 'lucide-vue-next';
import type { Story } from '../types';
import { listStories, deleteStory } from '../services/storyService';

const emit = defineEmits<{
  back: [];
  create: [];
  edit: [id: string];
  play: [story: Story];
  toast: [msg: string, type: 'success' | 'error'];
}>();

const stories = ref<Story[]>([]);
const loading = ref(true);
const deleting = ref('');

async function load() {
  loading.value = true;
  try {
    stories.value = await listStories();
  } catch (err: any) {
    emit('toast', `加载故事失败：${err.message || '未知错误'}`, 'error');
  } finally {
    loading.value = false;
  }
}

onMounted(load);

function modeLabel(mode: Story['mode']) {
  return mode === 'novel' ? '小说' : 'RPG';
}

function viewpointLabel(vp: Story['viewpoint']) {
  return vp === 'protagonist' ? '主角视角' : '导演视角';
}

function timeStr(iso: string) {
  try {
    return new Date(iso).toLocaleString();
  } catch {
    return '';
  }
}

async function handleDelete(story: Story) {
  if (!window.confirm(`确定删除故事「${story.title}」吗？\n其历史会话将无法继续。`)) return;
  deleting.value = story.id;
  try {
    await deleteStory(story.id);
    emit('toast', `已删除「${story.title}」`, 'success');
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
      <span class="manage-title">故事管理</span>
    </header>

    <div class="manage-content">
      <button class="create-btn" @click="emit('create')">
        <Plus :size="18" />
        <span>新建故事</span>
      </button>

      <div v-if="loading" class="empty-state">
        <Loader2 :size="32" class="spin" />
        <p>加载中...</p>
      </div>

      <div v-else-if="stories.length === 0" class="empty-state">
        <BookOpen :size="40" class="empty-icon" />
        <p>还没有故事</p>
        <span class="empty-hint">点击「新建故事」开启你的第一场叙事</span>
      </div>

      <div v-else class="story-list">
        <div v-for="story in stories" :key="story.id" class="story-row glass-vessel">
          <div class="story-info">
            <div class="story-title-row">
              <span class="story-title">{{ story.title }}</span>
              <span class="badge mode-badge" :class="story.mode">{{ modeLabel(story.mode) }}</span>
              <span class="badge vp-badge">{{ viewpointLabel(story.viewpoint) }}</span>
              <span v-for="tag in story.tags" :key="tag" class="story-tag">{{ tag }}</span>
            </div>
            <p class="story-desc">{{ story.world_setting || '暂无世界观设定' }}</p>
            <span class="story-time">更新于 {{ timeStr(story.updated_at) }}</span>
          </div>
          <div class="story-actions">
            <button class="action-btn play" @click="emit('play', story)" aria-label="开始叙事" title="开始叙事">
              <BookOpen :size="18" />
            </button>
            <button class="action-btn" @click="emit('edit', story.id)" aria-label="编辑" title="编辑">
              <Pencil :size="18" />
            </button>
            <button class="action-btn danger" :disabled="deleting === story.id" @click="handleDelete(story)" aria-label="删除" title="删除">
              <Loader2 v-if="deleting === story.id" :size="18" class="spin" />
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

.story-list { display: flex; flex-direction: column; gap: 12px; }

.story-row {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  border-radius: 16px;
  border: 1px solid var(--color-outline-variant);
}

.story-info { flex: 1; min-width: 0; }

.story-title-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.story-title { font-size: 16px; font-weight: 700; color: var(--color-on-surface); }

.badge {
  padding: 2px 10px;
  border-radius: 50px;
  font-size: 11px;
  font-weight: 600;
}
.mode-badge.novel { background: var(--color-secondary-container); color: var(--color-secondary); }
.mode-badge.rpg { background: var(--color-primary-container); color: var(--color-primary); }
.vp-badge { background: var(--color-outline-variant); color: var(--color-on-surface-variant); }

.story-tag {
  padding: 2px 10px;
  border-radius: 50px;
  background: var(--color-secondary-container);
  color: var(--color-secondary);
  font-size: 11px;
  font-weight: 600;
}

.story-desc {
  margin-top: 4px;
  font-size: 13px;
  color: var(--color-on-surface-variant);
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.story-time { font-size: 11px; color: var(--color-outline); }

.story-actions { display: flex; gap: 8px; flex-shrink: 0; }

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
.action-btn.play:hover { color: #059669; border-color: #059669; }
.action-btn.danger:hover { color: #dc2626; border-color: #dc2626; }
.action-btn:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
