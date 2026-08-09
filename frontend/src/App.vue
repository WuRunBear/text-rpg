<script setup lang="ts">
import { ref, watch, onMounted, onUnmounted, provide } from 'vue';
import LoginScreen from './components/LoginScreen.vue';
import WelcomeScreen from './components/WelcomeScreen.vue';
import NarrativeScreen from './components/NarrativeScreen.vue';
import LLMConfigScreen from './components/LLMConfigScreen.vue';
import ManageMenu, { type ManageTarget } from './components/ManageMenu.vue';
import NpcManageScreen from './components/NpcManageScreen.vue';
import NpcEditScreen from './components/NpcEditScreen.vue';
import ImportPromptScreen from './components/ImportPromptScreen.vue';
import StoryManageScreen from './components/StoryManageScreen.vue';
import StoryEditScreen from './components/StoryEditScreen.vue';
import LorebookManageScreen from './components/LorebookManageScreen.vue';
import LorebookEditScreen from './components/LorebookEditScreen.vue';
import ProfileScreen from './components/ProfileScreen.vue';
import VariablesScreen from './components/VariablesScreen.vue';
import Toast from './components/Toast.vue';
import type { Story } from './types';
import { loadLLMConfig, saveLLMConfig, type LLMConfig } from './services/llmService';
import { clearAuth, isLoggedIn, onAuthExpired } from './services/authService';

type Screen =
  | 'login'
  | 'welcome'
  | 'narrative'
  | 'config'
  | 'story-manage'
  | 'story-edit'
  | 'npc-manage'
  | 'npc-edit'
  | 'import-prompt'
  | 'lorebook-manage'
  | 'lorebook-edit'
  | 'profile'
  | 'variables';

const screen = ref<Screen>(isLoggedIn() ? 'welcome' : 'login');
const activeStory = ref<Story | null>(null);
const editingStoryId = ref('');
const editingNpcId = ref('');
const editingLorebookId = ref('');
const llmConfig = ref<LLMConfig | null>(null);
const manageOpen = ref(false);
const toastMsg = ref('');
const toastType = ref<'success' | 'error'>('success');
const showToast = ref(false);

// 主题系统
const theme = ref<'light' | 'dark'>('light');

let offAuthExpired: (() => void) | null = null;

onMounted(() => {
  const saved = localStorage.getItem('theme-mode') as 'light' | 'dark' | null;
  if (saved) theme.value = saved;
  document.documentElement.setAttribute('data-theme', theme.value);

  const config = loadLLMConfig();
  if (config) llmConfig.value = config;

  offAuthExpired = onAuthExpired(() => {
    manageOpen.value = false;
    screen.value = 'login';
  });
});

onUnmounted(() => {
  offAuthExpired?.();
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

function handleLogin() {
  screen.value = 'welcome';
}

function handleLogout() {
  clearAuth();
  manageOpen.value = false;
  activeStory.value = null;
  screen.value = 'login';
}

function enterNarrative(story: Story) {
  activeStory.value = story;
  screen.value = 'narrative';
}

function handlePlayStory(story: Story) {
  enterNarrative(story);
}

function handleCreateStory() {
  editingStoryId.value = '';
  screen.value = 'story-edit';
}

function handleEditStory(id: string) {
  editingStoryId.value = id;
  screen.value = 'story-edit';
}

function handleCreateNpc() {
  editingNpcId.value = '';
  screen.value = 'npc-edit';
}

function handleEditNpc(id: string) {
  editingNpcId.value = id;
  screen.value = 'npc-edit';
}

function handleManageNavigate(target: ManageTarget) {
  manageOpen.value = false;
  screen.value = target;
}

function handleSaveConfig(config: LLMConfig) {
  saveLLMConfig(config);
  llmConfig.value = config;
  showtoast('配置已保存', 'success');
  screen.value = 'welcome';
}

function handleBack() {
  if (screen.value === 'narrative') screen.value = 'welcome';
  else if (screen.value === 'story-manage') screen.value = 'welcome';
  else if (screen.value === 'story-edit') screen.value = 'welcome';
  else if (screen.value === 'npc-manage') screen.value = 'welcome';
  else if (screen.value === 'npc-edit') screen.value = 'welcome';
  else if (screen.value === 'import-prompt') screen.value = 'welcome';
  else if (screen.value === 'lorebook-manage') screen.value = 'welcome';
  else if (screen.value === 'lorebook-edit') screen.value = 'welcome';
  else if (screen.value === 'profile') screen.value = 'welcome';
  else if (screen.value === 'variables') screen.value = 'welcome';
  else if (screen.value === 'config') screen.value = 'welcome';
}
</script>

<template>
  <div class="app-root">
    <Transition name="fade" mode="out-in">
      <LoginScreen v-if="screen === 'login'" key="login" @login="handleLogin" />
      <WelcomeScreen
        v-else-if="screen === 'welcome'"
        key="welcome"
        @config="screen = 'config'"
        @manage="manageOpen = true"
        @play="handlePlayStory"
        @create-story="handleCreateStory"
        @toast="(msg, type) => showtoast(msg, type)"
      />
      <NarrativeScreen
        v-else-if="screen === 'narrative' && activeStory"
        key="narrative"
        :story="activeStory"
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
      <StoryManageScreen
        v-else-if="screen === 'story-manage'"
        key="story-manage"
        @back="handleBack"
        @create="handleCreateStory"
        @edit="handleEditStory"
        @play="handlePlayStory"
        @toast="(msg, type) => showtoast(msg, type)"
      />
      <StoryEditScreen
        v-else-if="screen === 'story-edit'"
        key="story-edit"
        :story-id="editingStoryId || undefined"
        @back="handleBack"
        @saved="() => { screen = 'story-manage' }"
        @toast="(msg, type) => showtoast(msg, type)"
      />
      <NpcManageScreen
        v-else-if="screen === 'npc-manage'"
        key="npc-manage"
        @back="handleBack"
        @create="handleCreateNpc"
        @edit="handleEditNpc"
        @toast="(msg, type) => showtoast(msg, type)"
      />
      <ImportPromptScreen
        v-else-if="screen === 'import-prompt'"
        key="import-prompt"
        @back="handleBack"
        @saved="() => { screen = 'story-manage' }"
        @toast="(msg, type) => showtoast(msg, type)"
      />
      <NpcEditScreen
        v-else-if="screen === 'npc-edit'"
        key="npc-edit"
        :npc-id="editingNpcId || undefined"
        @back="handleBack"
        @saved="() => { screen = 'npc-manage' }"
        @toast="(msg, type) => showtoast(msg, type)"
      />
      <LorebookManageScreen
        v-else-if="screen === 'lorebook-manage'"
        key="lorebook-manage"
        @back="handleBack"
        @create="screen = 'lorebook-edit'"
        @edit="(id) => { editingLorebookId = id; screen = 'lorebook-edit' }"
        @toast="(msg, type) => showtoast(msg, type)"
      />
      <LorebookEditScreen
        v-else-if="screen === 'lorebook-edit'"
        key="lorebook-edit"
        :entry-id="editingLorebookId || undefined"
        @back="handleBack"
        @saved="() => { screen = 'lorebook-manage' }"
        @toast="(msg, type) => showtoast(msg, type)"
      />
      <ProfileScreen
        v-else-if="screen === 'profile'"
        key="profile"
        @back="handleBack"
        @toast="(msg, type) => showtoast(msg, type)"
      />
      <VariablesScreen
        v-else-if="screen === 'variables'"
        key="variables"
        @back="handleBack"
        @toast="(msg, type) => showtoast(msg, type)"
      />
    </Transition>

    <Transition name="toast-anim">
      <Toast v-if="showToast" :message="toastMsg" :type="toastType" />
    </Transition>

    <Transition name="fade">
      <ManageMenu v-if="manageOpen" @close="manageOpen = false" @navigate="handleManageNavigate" @logout="handleLogout" />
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
