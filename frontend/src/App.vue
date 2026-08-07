<script setup lang="ts">
import { ref, watch, onMounted, provide } from 'vue';
import LandingScreen from './components/LandingScreen.vue';
import WelcomeScreen from './components/WelcomeScreen.vue';
import ChatScreen from './components/ChatScreen.vue';
import DivinationChatScreen from './components/DivinationChatScreen.vue';
import LLMConfigScreen from './components/LLMConfigScreen.vue';
import CustomSetupScreen from './components/CustomSetupScreen.vue';
import Toast from './components/Toast.vue';
import { type RoleConfig, type RoleType, ROLES } from './types';
import { loadLLMConfig, saveLLMConfig, type LLMConfig } from './services/llmService';
import { createCharacter } from './services/characterService';

type Screen = 'landing' | 'welcome' | 'chat' | 'config' | 'custom-setup' | 'divination';

const screen = ref<Screen>('landing');
const activeRole = ref<RoleConfig | null>(null);
const llmConfig = ref<LLMConfig | null>(null);
const toastMsg = ref('');
const toastType = ref<'success' | 'error'>('success');
const showToast = ref(false);

// 主题系统
const theme = ref<'light' | 'dark'>('light');

onMounted(() => {
  const saved = localStorage.getItem('theme-mode') as 'light' | 'dark' | null;
  if (saved) theme.value = saved;
  document.documentElement.setAttribute('data-theme', theme.value);

  const config = loadLLMConfig();
  if (config) llmConfig.value = config;
});

watch(theme, (t) => {
  document.documentElement.setAttribute('data-theme', t);
  localStorage.setItem('theme-mode', t);
});

function toggleTheme() {
  theme.value = theme.value === 'light' ? 'dark' : 'light';
}

provide('theme', theme);
provide('toggleTheme', toggleTheme);

function showtoast(message: string, type: 'success' | 'error') {
  toastMsg.value = message;
  toastType.value = type;
  showToast.value = true;
  setTimeout(() => { showToast.value = false; }, 3000);
}

function handleSelectRole(role: RoleConfig) {
  if (role.id === 'custom') {
    screen.value = 'custom-setup';
    return;
  }
  enterChat(role);
}

function enterChat(role: RoleConfig) {
  activeRole.value = role;
  screen.value = 'chat';
}

async function handleCustomStart(name: string, desc: string, fileContent: string) {
  let personality = `你现在扮演的角色是：${name}。`;
  if (desc) personality += `\n角色描述：${desc}`;
  if (fileContent) personality += `\n\n以下是角色的背景资料，请以此为基础进行角色扮演：\n${fileContent}`;
  try {
    const card = await createCharacter({ name, description: desc, personality });
    const customRole: RoleConfig = {
      ...ROLES.custom,
      id: card.id as RoleConfig['id'],
      name: card.name,
      title: desc ? desc.slice(0, 30) : '自定义角色',
      avatarImg: card.avatar_img || '',
    };
    enterChat(customRole);
  } catch (err: any) {
    showtoast(`角色创建失败：${err.message || '未知错误'}`, 'error');
  }
}

function handleSaveConfig(config: LLMConfig) {
  saveLLMConfig(config);
  llmConfig.value = config;
  showtoast('配置已保存', 'success');
  screen.value = 'welcome';
}

function handleBack() {
  if (screen.value === 'chat') screen.value = 'welcome';
  else if (screen.value === 'config') screen.value = 'welcome';
  else if (screen.value === 'custom-setup') screen.value = 'welcome';
  else if (screen.value === 'divination') screen.value = 'welcome';
}

function handleDivination() {
  activeRole.value = ROLES.divination;
  screen.value = 'divination';
}
</script>

<template>
  <div class="app-root">
    <Transition name="fade" mode="out-in">
      <LandingScreen v-if="screen === 'landing'" key="landing" @start="screen = 'welcome'" />
      <WelcomeScreen
        v-else-if="screen === 'welcome'"
        key="welcome"
        @config="screen = 'config'"
        @select-role="(roleId) => handleSelectRole(ROLES[roleId as RoleType])"
        @divination="handleDivination"
      />
      <ChatScreen
        v-else-if="screen === 'chat' && activeRole"
        key="chat"
        :role="activeRole"
        @back="handleBack"
        @toast="(msg, type) => showtoast(msg, type)"
      />
      <DivinationChatScreen
        v-else-if="screen === 'divination' && activeRole"
        key="divination"
        :role="activeRole"
        @back="handleBack"
        @toast="(msg, type) => showtoast(msg, type)"
      />
      <LLMConfigScreen
        v-else-if="screen === 'config'"
        key="config"
        :initial-config="llmConfig"
        @back="handleBack"
        @save="handleSaveConfig"
      />
      <CustomSetupScreen
        v-else-if="screen === 'custom-setup'"
        key="custom-setup"
        @back="handleBack"
        @start="handleCustomStart"
      />
    </Transition>

    <Transition name="toast-anim">
      <Toast v-if="showToast" :message="toastMsg" :type="toastType" />
    </Transition>
  </div>
</template>

<style scoped>
.app-root {
  min-height: 100vh;
  width: 100%;
  background: var(--surface);
}
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.25s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
.toast-anim-enter-active { animation: toast-in 0.3s ease-out; }
.toast-anim-leave-active { animation: toast-in 0.2s ease-in reverse; }
</style>
