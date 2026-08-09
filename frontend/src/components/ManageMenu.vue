<script setup lang="ts">
import { Users, BookOpen, UserCircle, SlidersHorizontal, X, Wand2, ScrollText, LogOut } from 'lucide-vue-next';

export type ManageTarget = 'story-manage' | 'npc-manage' | 'import-prompt' | 'lorebook-manage' | 'profile' | 'variables';

const emit = defineEmits<{
  close: [];
  navigate: [target: ManageTarget];
  logout: [];
}>();

const items: { target: ManageTarget; title: string; desc: string; icon: typeof Users }[] = [
  { target: 'story-manage', title: '故事管理', desc: '创建、编辑、删除故事', icon: ScrollText },
  { target: 'npc-manage', title: 'NPC 库管理', desc: '维护人物库（供故事 cast 引用）', icon: Users },
  { target: 'import-prompt', title: '从提示词导入', desc: '把已有设定提示词解析为 NPC 与世界书', icon: Wand2 },
  { target: 'lorebook-manage', title: '世界书管理', desc: '维护关键词触发的世界设定条目', icon: BookOpen },
  { target: 'profile', title: 'Persona 设置', desc: '配置你的姓名与角色人设', icon: UserCircle },
  { target: 'variables', title: '会话变量', desc: '查看与编辑各会话的 Chat Variables', icon: SlidersHorizontal },
];
</script>

<template>
  <div class="manage-overlay" @click.self="emit('close')">
    <div class="manage-menu glass-vessel">
      <div class="manage-header">
        <span class="manage-title">管理</span>
        <button class="icon-btn" @click="emit('close')" aria-label="关闭" title="关闭">
          <X :size="20" />
        </button>
      </div>
      <button
        v-for="item in items"
        :key="item.target"
        class="manage-item"
        @click="emit('navigate', item.target)"
      >
        <div class="manage-item-icon">
          <component :is="item.icon" :size="22" />
        </div>
        <div class="manage-item-body">
          <span class="manage-item-title">{{ item.title }}</span>
          <span class="manage-item-desc">{{ item.desc }}</span>
        </div>
      </button>
      <button class="manage-item logout-item" @click="emit('logout')">
        <div class="manage-item-icon">
          <LogOut :size="22" />
        </div>
        <div class="manage-item-body">
          <span class="manage-item-title">退出登录</span>
          <span class="manage-item-desc">注销当前账号并返回登录页</span>
        </div>
      </button>
    </div>
  </div>
</template>

<style scoped>
.manage-overlay {
  position: fixed;
  inset: 0;
  z-index: 100;
  background: rgba(0, 0, 0, 0.35);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  animation: fade-in 0.2s ease;
}

@keyframes fade-in {
  from { opacity: 0; }
  to { opacity: 1; }
}

.manage-menu {
  width: 100%;
  max-width: 420px;
  border-radius: 20px;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  animation: menu-in 0.25s ease;
}

@keyframes menu-in {
  from { opacity: 0; transform: translateY(12px) scale(0.98); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

.manage-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.manage-title {
  font-family: var(--font-headline);
  font-size: 20px;
  font-weight: 700;
  color: var(--color-on-surface);
}

.icon-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--color-on-surface-variant);
  padding: 6px;
  border-radius: 50%;
  display: flex;
  transition: background 0.2s;
}

.icon-btn:hover { background: var(--color-outline-variant); }

.manage-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  border-radius: 14px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-low);
  cursor: pointer;
  text-align: left;
  font: inherit;
  transition: all 0.2s;
}

.manage-item:hover {
  border-color: var(--color-primary);
  transform: translateY(-2px);
}

.manage-item-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  background: var(--color-primary-container);
  color: var(--color-primary);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.manage-item-body {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.manage-item-title {
  font-size: 15px;
  font-weight: 700;
  color: var(--color-on-surface);
}

.manage-item-desc {
  font-size: 12px;
  color: var(--color-on-surface-variant);
}

.logout-item:hover {
  border-color: var(--toast-error-text);
}

.logout-item .manage-item-icon {
  background: var(--toast-error-bg);
  color: var(--toast-error-text);
}
</style>
