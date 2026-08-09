<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { ArrowLeft, Loader2 } from 'lucide-vue-next';
import type { Npc } from '../types';
import { createNpc, getNpc, updateNpc } from '../services/npcService';
import { PRESET_THEMES, DEFAULT_CHAT_THEME, readCharacterTheme } from '../theme';

const props = defineProps<{ npcId?: string }>();

const emit = defineEmits<{
  back: [];
  saved: [npc: Npc];
  toast: [msg: string, type: 'success' | 'error'];
}>();

const isEdit = !!props.npcId;

const MACRO_HINT = '{{char}}、{{user}}、{{personality}} 等宏会自动渲染以下字段。';

const name = ref('');
const role = ref('');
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
  if (!props.npcId) return;
  loading.value = true;
  try {
    const npc = await getNpc(props.npcId!);
    name.value = npc.name;
    role.value = npc.role;
    description.value = npc.description;
    personality.value = npc.personality;
    scenario.value = npc.scenario;
    first_mes.value = npc.first_mes;
    mes_example.value = npc.mes_example;
    system_prompt.value = npc.system_prompt;
    post_history_instructions.value = npc.post_history_instructions;
    alternate_greetings.value = npc.alternate_greetings.join(', ');
    tags.value = npc.tags.join(', ');
    avatar_img.value = npc.avatar_img;
    const theme = readCharacterTheme(npc);
    const idx = PRESET_THEMES.findIndex((t) => t.primaryColor === theme.primaryColor);
    themeIndex.value = idx >= 0 ? idx : 0;
    const exSuggestions = npc.extensions?.suggestions;
    if (Array.isArray(exSuggestions)) suggestions.value = exSuggestions.join(', ');
  } catch (err: any) {
    emit('toast', `加载 NPC 失败：${err.message || '未知错误'}`, 'error');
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
    role: role.value.trim(),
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
    const npc = isEdit
      ? await updateNpc(props.npcId!, payload)
      : await createNpc(payload);
    emit('toast', isEdit ? 'NPC 已更新' : 'NPC 已创建', 'success');
    emit('saved', npc);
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
      <span class="edit-title">{{ isEdit ? '编辑 NPC' : '新建 NPC' }}</span>
    </header>

    <div v-if="loading" class="edit-form">
      <div class="empty-state">
        <Loader2 :size="32" class="spin" />
        <p>加载中...</p>
      </div>
    </div>

    <form v-else class="edit-form" @submit.prevent="handleSave">
      <p class="edit-desc">NPC 是人物库中的角色，供故事通过 cast 引用。重点维护性格与台词风格，{{ MACRO_HINT }}</p>

      <div class="form-group">
        <label>人物名称 <span class="required">*</span></label>
        <input v-model="name" type="text" placeholder="例如：诸葛亮、巴菲特、爱因斯坦..." />
      </div>

      <div class="form-group">
        <label>惯用身份 role（选填）</label>
        <input v-model="role" type="text" placeholder="例如：军师、导师、门卫" />
      </div>

      <div class="form-group">
        <label>人物描述</label>
        <textarea v-model="description" placeholder="一句话介绍人物背景" rows="2"></textarea>
      </div>

      <div class="form-group">
        <label>性格与台词风格</label>
        <textarea v-model="personality" placeholder="性格、说话风格、扮演规则（渲染到上下文，叙述者据此保持其台词风格）" rows="5"></textarea>
      </div>

      <div class="form-group">
        <label>开场白 first_mes</label>
        <textarea v-model="first_mes" placeholder="新会话注入的第一条人物消息" rows="3"></textarea>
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
        <textarea v-model="system_prompt" placeholder="可选，留空则按字段自动组装" rows="4"></textarea>
      </div>

      <div class="form-group">
        <label>历史末尾指令 post_history_instructions</label>
        <textarea v-model="post_history_instructions" placeholder="如：不要跳出人物。追加在历史末尾" rows="2"></textarea>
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
        <label>推荐语（逗号分隔）</label>
        <textarea v-model="suggestions" placeholder="用于叙事页快捷指令..." rows="2"></textarea>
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
        <span class="theme-preview-name">{{ name || '人物名称' }}</span>
        <span class="theme-preview-badge">预览主题</span>
      </div>

      <button class="save-btn" type="submit" :disabled="!name.trim() || saving">
        <Loader2 v-if="saving" :size="16" class="spin" />
        <span>{{ saving ? '保存中...' : isEdit ? '保存修改' : '创建 NPC' }}</span>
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
