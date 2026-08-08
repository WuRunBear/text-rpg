<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { ArrowLeft, Loader2 } from 'lucide-vue-next';
import type { CharacterCard } from '../types';
import { createCharacter, getCharacter, updateCharacter } from '../services/characterService';
import { PRESET_THEMES, DEFAULT_CHAT_THEME, readCharacterTheme } from '../theme';

const props = defineProps<{ characterId?: string }>();

const emit = defineEmits<{
  back: [];
  saved: [card: CharacterCard];
  toast: [msg: string, type: 'success' | 'error'];
}>();

const isEdit = !!props.characterId;

const MACRO_HINT = '{{char}}、{{user}}、{{personality}} 等宏会自动渲染以下字段。';

const name = ref('');
const description = ref('');
const personality = ref('');
const scenario = ref('');
const first_mes = ref('');
const mes_example = ref('');
const system_prompt = ref('');
const post_history_instructions = ref('');
const alternate_greetings = ref('');
const tags = ref('');
const avatar_img = ref('');
const suggestions = ref('');
const themeIndex = ref(0);
const loading = ref(false);
const saving = ref(false);

onMounted(async () => {
  if (!props.characterId) return;
  loading.value = true;
  try {
    const card = await getCharacter(props.characterId!);
    name.value = card.name;
    description.value = card.description;
    personality.value = card.personality;
    scenario.value = card.scenario;
    first_mes.value = card.first_mes;
    mes_example.value = card.mes_example;
    system_prompt.value = card.system_prompt;
    post_history_instructions.value = card.post_history_instructions;
    alternate_greetings.value = card.alternate_greetings.join(', ');
    tags.value = card.tags.join(', ');
    avatar_img.value = card.avatar_img;
    const theme = readCharacterTheme(card);
    const idx = PRESET_THEMES.findIndex((t) => t.primaryColor === theme.primaryColor);
    themeIndex.value = idx >= 0 ? idx : 0;
    const exSuggestions = card.extensions?.suggestions;
    if (Array.isArray(exSuggestions)) suggestions.value = exSuggestions.join(', ');
  } catch (err: any) {
    emit('toast', `加载角色卡失败：${err.message || '未知错误'}`, 'error');
  } finally {
    loading.value = false;
  }
});

function splitList(raw: string): string[] {
  return raw
    .split(/[,，]/)
    .map((s) => s.trim())
    .filter(Boolean);
}

async function handleSave() {
  if (!name.value.trim()) return;
  saving.value = true;
  const payload = {
    name: name.value.trim(),
    description: description.value.trim(),
    personality: personality.value,
    scenario: scenario.value,
    first_mes: first_mes.value,
    mes_example: mes_example.value,
    system_prompt: system_prompt.value,
    post_history_instructions: post_history_instructions.value,
    alternate_greetings: splitList(alternate_greetings.value),
    tags: splitList(tags.value),
    avatar_img: avatar_img.value.trim(),
    extensions: {
      theme: PRESET_THEMES[themeIndex.value] ?? DEFAULT_CHAT_THEME,
      suggestions: splitList(suggestions.value),
    },
  };
  try {
    const card = isEdit
      ? await updateCharacter(props.characterId!, payload)
      : await createCharacter(payload);
    emit('toast', isEdit ? '角色已更新' : '角色已创建', 'success');
    emit('saved', card);
  } catch (err: any) {
    emit('toast', `保存失败：${err.message || '未知错误'}`, 'error');
  } finally {
    saving.value = false;
  }
}
</script>

<template>
  <main class="edit-screen parchment-grain">
    <header class="edit-header glass-vessel">
      <button class="icon-btn" @click="emit('back')" aria-label="返回" title="返回">
        <ArrowLeft :size="20" />
      </button>
      <span class="edit-title">{{ isEdit ? '编辑角色' : '新建角色' }}</span>
    </header>

    <div v-if="loading" class="edit-form">
      <div class="empty-state">
        <Loader2 :size="32" class="spin" />
        <p>加载中...</p>
      </div>
    </div>

    <form v-else class="edit-form" @submit.prevent="handleSave">
      <p class="edit-desc">角色卡是提示词引擎的数据源，{{ MACRO_HINT }}</p>

      <div class="form-group">
        <label>角色名称 <span class="required">*</span></label>
        <input v-model="name" type="text" placeholder="例如：诸葛亮、巴菲特、爱因斯坦..." />
      </div>

      <div class="form-group">
        <label>角色描述</label>
        <textarea v-model="description" placeholder="一句话介绍角色背景" rows="2"></textarea>
      </div>

      <div class="form-group">
        <label>性格与扮演规则</label>
        <textarea v-model="personality" placeholder="性格、说话风格、扮演规则（渲染到上下文）" rows="5"></textarea>
      </div>

      <div class="form-group">
        <label>开场白 first_mes</label>
        <textarea v-model="first_mes" placeholder="新会话注入的第一条角色消息" rows="3"></textarea>
      </div>

      <div class="form-group">
        <label>场景设定 scenario</label>
        <textarea v-model="scenario" placeholder="世界场景/开局设定" rows="3"></textarea>
      </div>

      <div class="form-group">
        <label>示例对话 mes_example</label>
        <textarea v-model="mes_example" placeholder="few-shot 示例对话，格式：用户：...\n角色：..." rows="4"></textarea>
      </div>

      <div class="form-group">
        <label>全局 system_prompt（可选覆盖）</label>
        <textarea v-model="system_prompt" placeholder="可选，留空则按角色卡字段自动组装" rows="4"></textarea>
      </div>

      <div class="form-group">
        <label>历史末尾指令 post_history_instructions</label>
        <textarea v-model="post_history_instructions" placeholder="如：不要跳出角色。追加在历史末尾" rows="2"></textarea>
      </div>

      <div class="form-group">
        <label>备选开场白（逗号分隔的多段话）</label>
        <textarea v-model="alternate_greetings" placeholder="每段一行或逗号分隔" rows="2"></textarea>
      </div>

      <div class="form-group">
        <label>标签（逗号分隔）</label>
        <input v-model="tags" type="text" placeholder="导师, 志愿填报" />
      </div>

      <div class="form-group">
        <label>头像路径（选填）</label>
        <input v-model="avatar_img" type="text" placeholder="/images/xxx.png 或 http(s)://..." />
      </div>

      <div class="form-group">
        <label>推荐语（逗号分隔，聊天页快捷提问）</label>
        <textarea v-model="suggestions" placeholder="帮我分析一下..." rows="2"></textarea>
      </div>

      <div class="form-group">
        <label>主题色</label>
        <div class="theme-swatches">
          <button
            v-for="(t, i) in PRESET_THEMES"
            :key="i"
            type="button"
            class="theme-swatch"
            :class="{ active: themeIndex === i }"
            :style="{ background: t.headerGradient }"
            @click="themeIndex = i"
            :title="`主题 ${i + 1}`"
          ></button>
        </div>
      </div>

      <div class="theme-preview" :style="{ background: PRESET_THEMES[themeIndex].cardBg, borderColor: PRESET_THEMES[themeIndex].cardBorder }">
        <span class="theme-preview-name">{{ name || '角色名称' }}</span>
        <span class="theme-preview-badge">预览主题</span>
      </div>

      <button class="save-btn" type="submit" :disabled="!name.trim() || saving">
        <Loader2 v-if="saving" :size="16" class="spin" />
        <span>{{ saving ? '保存中...' : isEdit ? '保存修改' : '创建角色' }}</span>
      </button>
    </form>
  </main>
</template>

<style scoped>
.edit-screen {
  width: 100%;
  min-height: 100vh;
  background: var(--color-background);
}

.edit-header {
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

.edit-title {
  font-family: var(--font-headline);
  font-size: 20px;
  font-weight: 600;
  color: var(--color-on-surface);
}

.edit-form {
  max-width: 560px;
  margin: 0 auto;
  padding: 80px 20px 48px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.edit-desc { font-size: 13px; color: var(--color-on-surface-variant); line-height: 1.6; }
.required { color: #dc2626; }

.form-group { display: flex; flex-direction: column; gap: 8px; }
.form-group label { font-size: 14px; font-weight: 600; color: var(--color-on-surface); }
.form-group input,
.form-group textarea {
  width: 100%;
  padding: 12px 16px;
  border-radius: 12px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-lowest);
  font-size: 14px;
  color: var(--color-on-surface);
  font-family: var(--font-sans);
  outline: none;
  resize: vertical;
  transition: border-color 0.2s;
  box-sizing: border-box;
}
.form-group input:focus,
.form-group textarea:focus { border-color: var(--color-primary); }
.form-group input::placeholder,
.form-group textarea::placeholder { color: var(--color-outline); }

.theme-swatches { display: flex; gap: 12px; flex-wrap: wrap; }
.theme-swatch {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  border: 3px solid var(--color-surface-container-lowest);
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 2px 8px var(--shadow);
}
.theme-swatch:hover { transform: scale(1.1); }
.theme-swatch.active { border-color: var(--color-primary); box-shadow: 0 0 0 3px var(--color-primary-container); }

.theme-preview {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  border-radius: 14px;
  border: 1px solid;
  color: #fff;
}
.theme-preview-name { font-weight: 700; font-size: 15px; }
.theme-preview-badge {
  margin-left: auto;
  padding: 4px 12px;
  border-radius: 50px;
  background: rgba(255, 255, 255, 0.2);
  font-size: 11px;
}

.save-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 14px 24px;
  border-radius: 14px;
  border: none;
  background: var(--color-primary);
  color: #fff;
  font-size: 15px;
  font-weight: 700;
  font-family: var(--font-sans);
  cursor: pointer;
  transition: all 0.2s;
}
.save-btn:hover { box-shadow: 0 4px 16px var(--shadow-lg); }
.save-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 48px 0;
  color: var(--color-on-surface-variant);
}
.spin { animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
