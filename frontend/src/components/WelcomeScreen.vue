<script setup lang="ts">
import { ref, inject, onMounted, type Ref } from 'vue';
import {
  Sparkles,
  Sun,
  Moon,
  Settings,
  Plus,
  Library,
  Loader2,
  BookOpen,
} from 'lucide-vue-next';
import type { Story } from '../types';
import { listStories } from '../services/storyService';

const emit = defineEmits<{
  config: [];
  manage: [];
  play: [story: Story];
  createStory: [];
  toast: [msg: string, type: 'success' | 'error'];
}>();

const theme = inject<Ref<'light' | 'dark'>>('theme')!;
const toggleTheme = inject<() => void>('toggleTheme')!;

const stories = ref<Story[]>([]);
const loading = ref(true);

function modeLabel(mode: Story['mode']) {
  return mode === 'novel' ? '小说' : 'RPG';
}

function viewpointLabel(vp: Story['viewpoint']) {
  return vp === 'protagonist' ? '主角视角' : '导演视角';
}

function timeStr(iso: string) {
  try {
    return new Date(iso).toLocaleDateString();
  } catch {
    return '';
  }
}

onMounted(async () => {
  loading.value = true;
  try {
    stories.value = await listStories();
  } catch (err: any) {
    emit('toast', `加载故事失败：${err.message || '未知错误'}`, 'error');
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div class="welcome-screen parchment-grain">
    <!-- 固定顶部导航 -->
    <header class="welcome-header glass-vessel">
      <div class="header-container">
        <div class="brand">
          <Sparkles :size="24" class="brand-icon" />
          <span class="brand-name">灵境奥秘</span>
        </div>
        <div class="header-actions">
          <button
            class="icon-btn"
            @click="toggleTheme"
            :aria-label="theme === 'dark' ? '切换浅色主题' : '切换深色主题'"
            :title="theme === 'dark' ? '切换浅色主题' : '切换深色主题'"
          >
            <Sun v-if="theme === 'dark'" :size="20" />
            <Moon v-else :size="20" />
          </button>
          <button class="icon-btn" @click="emit('manage')" aria-label="管理" title="管理">
            <Library :size="20" />
          </button>
          <button class="icon-btn" @click="emit('config')" aria-label="配置AI模型" title="配置AI模型">
            <Settings :size="20" />
          </button>
        </div>
      </div>
      <div class="header-divider"></div>
    </header>

    <main class="welcome-content">
      <!-- Hero区域 -->
      <section class="hero-section">
        <div class="star-decoration">
          <Sparkles :size="96" />
        </div>
        <h1 class="hero-title">开始你的故事</h1>
        <p class="hero-subtitle">AI 叙述者，为你续写每一章</p>
      </section>

      <!-- 故事列表 -->
      <section class="story-grid">
        <div v-if="loading" class="empty-state">
          <Loader2 :size="32" class="spin" />
          <p>加载中...</p>
        </div>

        <div v-else-if="stories.length === 0" class="empty-state">
          <BookOpen :size="40" class="empty-icon" />
          <p class="empty-title">还没有故事</p>
          <p class="empty-hint">创建你的第一个故事，开启叙事之旅</p>
          <button class="create-btn" @click="emit('createStory')">
            <Plus :size="18" />
            <span>新建故事</span>
          </button>
        </div>

        <template v-else>
          <button
            v-for="story in stories"
            :key="story.id"
            class="story-card"
            @click="emit('play', story)"
          >
            <div class="card-banner">
              <div class="card-avatar">
                <BookOpen :size="28" />
              </div>
              <span class="card-badge" :class="story.mode">{{ modeLabel(story.mode) }}</span>
            </div>
            <div class="card-body">
              <h3 class="card-title">{{ story.title }}</h3>
              <p class="card-desc">{{ story.world_setting || '暂无世界观设定' }}</p>
              <div class="card-tags">
                <span class="card-tag">{{ viewpointLabel(story.viewpoint) }}</span>
                <span v-for="tag in story.tags" :key="tag" class="card-tag">{{ tag }}</span>
                <span class="card-time">更新于 {{ timeStr(story.updated_at) }}</span>
              </div>
            </div>
          </button>

          <button class="story-card create-card" @click="emit('createStory')">
            <div class="card-banner create-banner">
              <Plus :size="40" />
            </div>
            <div class="card-body">
              <h3 class="card-title">新建故事</h3>
              <p class="card-desc">小说续写或文字冒险，由你设定世界观</p>
            </div>
          </button>
        </template>
      </section>
    </main>
  </div>
</template>

<style scoped>
.welcome-screen {
  min-height: 100vh;
  width: 100%;
  position: relative;
}

/* 固定顶部导航 */
.welcome-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 50;
  box-shadow: 0 12px 32px rgba(28, 28, 24, 0.04);
}

.header-container {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  height: 64px;
  max-width: 1400px;
  margin: 0 auto;
}

.brand {
  display: flex;
  align-items: center;
  gap: 8px;
}

.brand-icon {
  color: var(--color-primary);
}

.brand-name {
  font-family: var(--font-headline);
  font-size: 20px;
  font-weight: 700;
  letter-spacing: 0.3em;
  text-transform: uppercase;
  color: var(--color-primary);
}

.header-actions {
  display: flex;
  gap: 16px;
  align-items: center;
}

.icon-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--color-on-surface-variant);
  transition: color 0.2s;
  padding: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.icon-btn:hover {
  color: var(--color-primary);
}

.header-divider {
  height: 1px;
  width: 100%;
  background: linear-gradient(to right, transparent, var(--color-outline-variant) 30%, var(--color-outline-variant) 70%, transparent);
}

/* 主内容区 */
.welcome-content {
  padding: 96px 24px 64px;
  max-width: 1400px;
  margin: 0 auto;
}

/* Hero区域 */
.hero-section {
  text-align: center;
  margin-bottom: 48px;
  position: relative;
}

.star-decoration {
  position: absolute;
  top: -48px;
  left: 50%;
  transform: translateX(-50%);
  color: var(--color-primary-container);
  opacity: 0.2;
  pointer-events: none;
}

.hero-title {
  font-family: var(--font-headline);
  font-size: clamp(32px, 6vw, 48px);
  font-weight: 400;
  color: var(--color-on-surface);
  margin-bottom: 16px;
  letter-spacing: -0.02em;
}

.hero-subtitle {
  font-family: var(--font-label);
  font-size: 12px;
  font-weight: 400;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--color-outline);
  font-style: italic;
}

/* 故事卡片网格 */
.story-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 24px;
}

@media (min-width: 768px) {
  .story-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (min-width: 1100px) {
  .story-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

.story-card {
  background: var(--color-surface-container-low);
  border: 1px solid var(--color-outline-variant);
  border-radius: 16px;
  overflow: hidden;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  width: 100%;
  padding: 0;
  text-align: left;
  font: inherit;
  transition: all 0.3s;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.story-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.1);
}

.card-banner {
  height: 96px;
  display: flex;
  align-items: center;
  padding: 16px 20px;
  gap: 12px;
  position: relative;
  background: var(--color-primary-container);
  color: var(--color-primary);
}

.card-avatar {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-surface-container-lowest);
  flex-shrink: 0;
}

.card-badge {
  margin-left: auto;
  padding: 4px 14px;
  border-radius: 50px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.05em;
}
.card-badge.novel { background: var(--color-secondary); color: #fff; }
.card-badge.rpg { background: var(--color-primary); color: #fff; }

.card-body {
  padding: 20px;
}

.card-title {
  font-family: var(--font-headline);
  font-size: 20px;
  font-weight: 700;
  color: var(--color-on-surface);
  margin: 0 0 8px;
}

.card-desc {
  font-family: var(--font-body);
  font-size: 13px;
  line-height: 1.6;
  color: var(--color-on-surface-variant);
  margin: 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-tags {
  display: flex;
  gap: 6px;
  margin-top: 12px;
  flex-wrap: wrap;
  align-items: center;
}

.card-tag {
  padding: 3px 10px;
  border-radius: 50px;
  background: var(--color-secondary-container);
  color: var(--color-secondary);
  font-size: 11px;
  font-weight: 600;
}

.card-time {
  font-size: 11px;
  color: var(--color-outline);
  margin-left: auto;
}

/* 创建卡片 */
.create-card .card-banner {
  justify-content: center;
  color: var(--color-primary);
  background: var(--color-primary-container);
}

.create-card .card-body { text-align: center; }

/* 空态 */
.empty-state {
  grid-column: 1 / -1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 64px 0;
  color: var(--color-on-surface-variant);
  text-align: center;
}

.empty-icon { color: var(--color-primary); }
.empty-title { font-size: 18px; font-weight: 700; color: var(--color-on-surface); margin: 0; }
.empty-hint { font-size: 13px; color: var(--color-outline); margin: 0; }
.spin { animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

.create-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 28px;
  border-radius: 50px;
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

/* 移动端优化 */
@media (max-width: 768px) {
  .welcome-content {
    padding: 80px 16px 48px;
  }

  .hero-section {
    margin-bottom: 32px;
  }

  .star-decoration {
    display: none;
  }
}
</style>
