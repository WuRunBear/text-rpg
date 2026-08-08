<script setup lang="ts">
import { ref, watch, onMounted, provide } from 'vue';
import LandingScreen from './components/LandingScreen.vue';
import WelcomeScreen from './components/WelcomeScreen.vue';
import ChatScreen from './components/ChatScreen.vue';
import LLMConfigScreen from './components/LLMConfigScreen.vue';
import ManageMenu, { type ManageTarget } from './components/ManageMenu.vue';
import CharacterManageScreen from './components/CharacterManageScreen.vue';
import CharacterEditScreen from './components/CharacterEditScreen.vue';
import ImportPromptScreen from './components/ImportPromptScreen.vue';
import LorebookManageScreen from './components/LorebookManageScreen.vue';
import LorebookEditScreen from './components/LorebookEditScreen.vue';
import ProfileScreen from './components/ProfileScreen.vue';
import VariablesScreen from './components/VariablesScreen.vue';
import Toast from './components/Toast.vue';
import type { CharacterCard } from './types';
import { loadLLMConfig, saveLLMConfig, type LLMConfig } from './services/llmService';

type Screen =
  | 'landing'
  | 'welcome'
  | 'chat'
  | 'config'
  | 'character-manage'
  | 'character-edit'
  | 'import-prompt'
  | 'lorebook-manage'
  | 'lorebook-edit'
  | 'profile'
  | 'variables';

const screen = ref<Screen>('landing');
const activeCharacter = ref<CharacterCard | null>(null);
const editingCharacterId = ref('');
const editingLorebookId = ref('');
const llmConfig = ref<LLMConfig | null>(null);
const manageOpen = ref(false);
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

function enterChat(character: CharacterCard) {
  activeCharacter.value = character;
  screen.value = 'chat';
}

function handleSelectCharacter(card: CharacterCard) {
  enterChat(card);
}

function handleCreateCharacter() {
  editingCharacterId.value = '';
  screen.value = 'character-edit';
}

function handleEditCharacter(id: string) {
  editingCharacterId.value = id;
  screen.value = 'character-edit';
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
  if (screen.value === 'chat') screen.value = 'welcome';
  else if (screen.value === 'character-manage') screen.value = 'welcome';
  else if (screen.value === 'character-edit') screen.value = 'welcome';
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
      <LandingScreen v-if="screen === 'landing'" key="landing" @start="screen = 'welcome'" />
      <WelcomeScreen
        v-else-if="screen === 'welcome'"
        key="welcome"
        @config="screen = 'config'"
        @manage="manageOpen = true"
        @select-character="handleSelectCharacter"
        @create-character="handleCreateCharacter"
        @toast="(msg, type) => showtoast(msg, type)"
      />
      <ChatScreen
        v-else-if="screen === 'chat' && activeCharacter"
        key="chat"
        :character="activeCharacter"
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
      <CharacterManageScreen
        v-else-if="screen === 'character-manage'"
        key="character-manage"
        @back="handleBack"
        @create="handleCreateCharacter"
        @edit="handleEditCharacter"
        @import-prompt="screen = 'import-prompt'"
        @toast="(msg, type) => showtoast(msg, type)"
      />
      <ImportPromptScreen
        v-else-if="screen === 'import-prompt'"
        key="import-prompt"
        @back="handleBack"
        @saved="() => { screen = 'character-manage' }"
        @toast="(msg, type) => showtoast(msg, type)"
      />
      <CharacterEditScreen
        v-else-if="screen === 'character-edit'"
        key="character-edit"
        :character-id="editingCharacterId || undefined"
        @back="handleBack"
        @saved="() => { screen = 'character-manage' }"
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
      <ManageMenu v-if="manageOpen" @close="manageOpen = false" @navigate="handleManageNavigate" />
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
