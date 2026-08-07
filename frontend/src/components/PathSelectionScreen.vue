<script setup lang="ts">
import { inject, type Ref } from 'vue';
import { GraduationCap, Heart, Banknote, Sparkles, ArrowLeft, ChevronRight, Settings, Sun, Moon } from 'lucide-vue-next';
import { ROLES, type RoleConfig, type RoleType } from '../types';

const props = defineProps<{ hasConfig: boolean }>();
const emit = defineEmits<{
  select: [role: RoleConfig];
  back: [];
  config: [];
}>();

const theme = inject<Ref<'light' | 'dark'>>('theme')!;
const toggleTheme = inject<() => void>('toggleTheme')!;

const roleList: RoleType[] = ['zhangxuefeng', 'tongjincheng', 'elonmusk'];

function getIcon(id: RoleType) {
  if (id === 'zhangxuefeng') return GraduationCap;
  if (id === 'tongjincheng') return Heart;
  if (id === 'elonmusk') return Banknote;
  return Sparkles;
}

function getIconBg(role: RoleConfig) {
  return role.theme.iconBg;
}
function getIconColor(role: RoleConfig) {
  return role.theme.iconColor;
}
</script>

<template>
  <main class="paths-screen">
    <!-- 背景装饰 -->
    <div class="paths-bg-orb orb-1"></div>
    <div class="paths-bg-orb orb-2"></div>

    <!-- 头部 -->
    <header class="paths-header">
      <button class="back-btn" @click="emit('back')" aria-label="返回" title="返回">
        <ArrowLeft :size="20" />
      </button>
      <span class="header-title">灵境对谈</span>
      <div class="header-spacer"></div>
      <button class="theme-btn" @click="toggleTheme" title="切换主题" aria-label="切换主题">
        <Sun v-if="theme === 'dark'" :size="18" />
        <Moon v-else :size="18" />
      </button>
      <button
        class="config-btn"
        :class="{ pulse: !hasConfig }"
        @click="emit('config')"
        :title="hasConfig ? '修改AI模型配置' : '请先配置AI模型'"
        :aria-label="hasConfig ? '修改AI模型配置' : '请先配置AI模型'"
      >
        <Settings :size="18" />
      </button>
    </header>

    <!-- 标题区 -->
    <section class="paths-title">
      <h1>选择你的角色</h1>
      <p>在这充满无限可能的画布上，选择你想开启的篇章</p>
    </section>

    <!-- 角色卡片 -->
    <section class="role-list">
      <button
        v-for="(roleId, index) in roleList"
        :key="roleId"
        class="role-card"
        :style="{ animationDelay: `${index * 0.08}s` }"
        @click="emit('select', ROLES[roleId])"
        :aria-label="`选择${ROLES[roleId].name}`"
      >
        <div class="role-avatar" :style="{ background: getIconBg(ROLES[roleId]), color: getIconColor(ROLES[roleId]) }">
          <component :is="getIcon(roleId)" :size="26" />
        </div>
        <div class="role-info">
          <h3>{{ ROLES[roleId].name }}</h3>
          <p>{{ ROLES[roleId].title }}</p>
        </div>
        <ChevronRight :size="18" class="role-arrow" />
      </button>

      <!-- 自定义角色 -->
      <button
        class="role-card custom-card"
        :style="{ animationDelay: `${roleList.length * 0.08}s` }"
        @click="emit('select', ROLES.custom)"
        aria-label="选择自定义角色"
      >
        <div class="role-avatar custom-avatar">
          <Sparkles :size="26" />
        </div>
        <div class="role-info">
          <h3>自定义角色</h3>
          <p>上传素材，创造你的专属AI对话伙伴</p>
        </div>
        <ChevronRight :size="18" class="role-arrow" />
      </button>
    </section>
  </main>
</template>

<style scoped>
.paths-screen {
  width: 100%;
  max-width: 560px;
  margin: 0 auto;
  padding: 24px 20px 100px;
  min-height: 100vh;
  position: relative;
  overflow: hidden;
  animation: slide-up 0.35s ease-out;
}

/* 背景光球 */
.paths-bg-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  pointer-events: none;
  transition: background 0.5s;
}
.orb-1 {
  width: 400px;
  height: 400px;
  top: -15%;
  right: -20%;
  background: var(--orb-color-1);
}
.orb-2 {
  width: 250px;
  height: 250px;
  bottom: 10%;
  left: -15%;
  background: var(--orb-color-2);
}

/* 头部 */
.paths-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 40px;
  position: relative;
  z-index: 10;
}
.back-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--on-surface);
  padding: 8px;
  border-radius: 50%;
  display: flex;
  transition: all 0.2s;
}
.back-btn:hover { background: var(--surface-container-low); }

.header-title {
  font-family: var(--font-headline);
  font-size: 20px;
  font-weight: 800;
  color: var(--on-surface);
}

.header-spacer { flex: 1; }

.theme-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--on-surface-variant);
  padding: 8px;
  border-radius: 50%;
  display: flex;
  transition: all 0.2s;
}
.theme-btn:hover { color: var(--primary); background: var(--surface-container-low); }

.config-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--on-surface-variant);
  padding: 8px;
  border-radius: 50%;
  display: flex;
  transition: all 0.2s;
}
.config-btn:hover { color: var(--primary); background: var(--surface-container-low); }
.config-btn.pulse {
  color: var(--elon-primary);
  animation: pulse-glow 2s ease-in-out infinite;
}
@keyframes pulse-glow {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

/* 标题区 */
.paths-title {
  margin-bottom: 36px;
  position: relative;
  z-index: 10;
}
.paths-title h1 {
  font-size: 32px;
  font-weight: 800;
  color: var(--on-surface);
  margin-bottom: 8px;
  letter-spacing: -0.02em;
}
.paths-title p {
  font-size: 14px;
  color: var(--on-surface-variant);
  line-height: 1.6;
}

/* 角色列表 */
.role-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  position: relative;
  z-index: 10;
}

.role-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px 16px;
  border-radius: 20px;
  cursor: pointer;
  width: 100%;
  text-align: left;
  font: inherit;
  transition: all 0.3s;
  background: var(--surface-card);
  border: 1px solid var(--surface-card-border);
  box-shadow: 0 4px 16px var(--shadow);
  backdrop-filter: blur(10px);
  animation: card-in 0.4s ease-out both;
}
.role-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 32px var(--shadow-lg);
  border-color: var(--primary);
}

@keyframes card-in {
  from {
    opacity: 0;
    transform: translateY(12px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.role-avatar {
  width: 52px;
  height: 52px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: transform 0.3s;
}
.role-card:hover .role-avatar {
  transform: scale(1.08);
}

.custom-avatar {
  background: var(--custom-icon-bg);
  color: var(--custom-primary);
}

.role-info {
  flex: 1;
  min-width: 0;
}
.role-info h3 {
  font-size: 16px;
  font-weight: 700;
  color: var(--on-surface);
  margin-bottom: 2px;
}
.role-info p {
  font-size: 13px;
  color: var(--on-surface-variant);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.role-arrow {
  color: var(--outline);
  flex-shrink: 0;
  transition: all 0.2s;
}
.role-card:hover .role-arrow {
  color: var(--primary);
  transform: translateX(4px);
}

/* 自定义角色特殊样式 */
.custom-card {
  border-style: dashed;
}

@media (max-width: 480px) {
  .paths-title h1 { font-size: 28px; }
}
</style>
