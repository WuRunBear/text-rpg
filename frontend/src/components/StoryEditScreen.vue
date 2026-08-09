<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { ArrowLeft, Loader2, Plus, Trash2 } from 'lucide-vue-next';
import type { Npc, LorebookEntry, Story, StoryMode, Viewpoint, NpcRole } from '../types';
import { createStory, getStory, updateStory } from '../services/storyService';
import { listNpcs } from '../services/npcService';
import { listLorebook } from '../services/lorebookService';

const props = defineProps<{ storyId?: string }>();

const emit = defineEmits<{
  back: [];
  saved: [story: Story];
  toast: [msg: string, type: 'success' | 'error'];
}>();

const isEdit = !!props.storyId;

const title = ref('');
const mode = ref<StoryMode>('novel');
const viewpoint = ref<Viewpoint>('protagonist');
const genre = ref('');
const world_setting = ref('');
const style = ref('');
const opening = ref('');
const protagonist = ref('');
const system_prompt = ref('');
const post_history_instructions = ref('');
const cast = ref<NpcRole[]>([{ npc_id: '', role: '', intro: '' }]);
const lorebook_entry_ids = ref<string[]>([]);
const tags = ref('');

const npcs = ref<Npc[]>([]);
const lorebook = ref<LorebookEntry[]>([]);
const loading = ref(false);
const saving = ref(false);

function splitList(raw: string): string[] {
  return raw
    .split(/[,，]/)
    .map((s) => s.trim())
    .filter(Boolean);
}

onMounted(async () => {
  loading.value = true;
  try {
    const [npcList, loreList] = await Promise.all([listNpcs(), listLorebook()]);
    npcs.value = npcList;
    lorebook.value = loreList.filter((e) => e.enabled);

    if (props.storyId) {
      const story = await getStory(props.storyId!);
      title.value = story.title;
      mode.value = story.mode;
      viewpoint.value = story.viewpoint;
      genre.value = story.genre;
      world_setting.value = story.world_setting;
      style.value = story.style;
      opening.value = story.opening;
      protagonist.value = story.protagonist;
      system_prompt.value = story.system_prompt;
      post_history_instructions.value = story.post_history_instructions;
      cast.value = story.cast.length ? story.cast.map((c) => ({ ...c })) : [{ npc_id: '', role: '', intro: '' }];
      lorebook_entry_ids.value = [...story.lorebook_entry_ids];
      tags.value = story.tags.join(', ');
    }
  } catch (err: any) {
    emit('toast', `加载数据失败：${err.message || '未知错误'}`, 'error');
  } finally {
    loading.value = false;
  }
});

function addCastRow() {
  cast.value.push({ npc_id: '', role: '', intro: '' });
}

function removeCastRow(index: number) {
  cast.value.splice(index, 1);
}

function toggleLoreEntry(id: string) {
  const i = lorebook_entry_ids.value.indexOf(id);
  if (i >= 0) lorebook_entry_ids.value.splice(i, 1);
  else lorebook_entry_ids.value.push(id);
}

async function handleSave() {
  if (!title.value.trim()) return;
  saving.value = true;
  const payload = {
    title: title.value.trim(),
    mode: mode.value,
    viewpoint: viewpoint.value,
    genre: genre.value.trim(),
    world_setting: world_setting.value,
    style: style.value,
    opening: opening.value,
    protagonist: protagonist.value,
    system_prompt: system_prompt.value,
    post_history_instructions: post_history_instructions.value,
    cast: cast.value.filter((c) => c.npc_id),
    lorebook_entry_ids: lorebook_entry_ids.value,
    tags: splitList(tags.value),
  };
  try {
    const story = isEdit
      ? await updateStory(props.storyId!, payload)
      : await createStory(payload);
    emit('toast', isEdit ? '故事已更新' : '故事已创建', 'success');
    emit('saved', story);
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
      <span class="edit-title">{{ isEdit ? '编辑故事' : '新建故事' }}</span>
    </header>

    <div v-if="loading" class="edit-form">
      <div class="empty-state">
        <Loader2 :size="32" class="spin" />
        <p>加载中...</p>
      </div>
    </div>

    <form v-else class="edit-form" @submit.prevent="handleSave">
      <p class="edit-desc">AI 作为叙述者/主持人推进剧情。好的世界观设定是叙事连贯性的基础。</p>

      <div class="form-group">
        <label>故事标题 <span class="required">*</span></label>
        <input v-model="title" type="text" placeholder="例如：雾都迷案、星海征途..." />
      </div>

      <div class="form-group">
        <label>叙事模式</label>
        <div class="radio-row">
          <label class="radio-item">
            <input type="radio" value="novel" v-model="mode" />
            <span>小说续写</span>
          </label>
          <label class="radio-item">
            <input type="radio" value="rpg" v-model="mode" />
            <span>文字冒险 RPG</span>
          </label>
        </div>
      </div>

      <div class="form-group">
        <label>视角</label>
        <div class="radio-row">
          <label class="radio-item">
            <input type="radio" value="protagonist" v-model="viewpoint" />
            <span>主角视角（第二人称「你」）</span>
          </label>
          <label class="radio-item">
            <input type="radio" value="director" v-model="viewpoint" />
            <span>导演视角（第三人称上帝视角）</span>
          </label>
        </div>
      </div>

      <div class="form-group">
        <label>题材 genre</label>
        <input v-model="genre" type="text" placeholder="例如：悬疑、玄幻、科幻（novel 模式使用）" />
      </div>

      <div class="form-group">
        <label>世界观 world_setting <span class="required">*</span></label>
        <textarea v-model="world_setting" placeholder="故事发生的世界、规则、势力等核心设定" rows="6"></textarea>
      </div>

      <div class="form-group">
        <label>文风 style</label>
        <textarea v-model="style" placeholder="例如：冷峻克制、诙谐轻松、古白话（novel 模式使用）" rows="2"></textarea>
      </div>

      <div class="form-group">
        <label>主角 protagonist</label>
        <input v-model="protagonist" type="text" placeholder="例如：侦探阿雾（rpg 模式使用）" />
      </div>

      <div class="form-group">
        <label>开场 opening</label>
        <textarea v-model="opening" placeholder="新会话注入的第一段叙述" rows="3"></textarea>
      </div>

      <div class="form-group">
        <label>系统提示 system_prompt（可选覆盖）</label>
        <textarea v-model="system_prompt" placeholder="可选，留空则按模式自动组装叙述者指令" rows="4"></textarea>
      </div>

      <div class="form-group">
        <label>历史末尾指令 post_history_instructions</label>
        <textarea v-model="post_history_instructions" placeholder="如：不要替用户做决定、不要剧透结局" rows="2"></textarea>
      </div>

      <div class="form-group">
        <label>出场人物 cast（引用 NPC 库）</label>
        <div v-for="(row, i) in cast" :key="i" class="cast-row">
          <select v-model="row.npc_id" class="cast-select">
            <option value="">选择 NPC...</option>
            <option v-for="n in npcs" :key="n.id" :value="n.id">{{ n.name }}{{ n.role ? `（${n.role}）` : '' }}</option>
          </select>
          <input v-model="row.role" type="text" placeholder="身份" class="cast-role" />
          <input v-model="row.intro" type="text" placeholder="介绍" class="cast-intro" />
          <button type="button" class="del-btn" @click="removeCastRow(i)" aria-label="删除" title="删除">
            <Trash2 :size="16" />
          </button>
        </div>
        <button type="button" class="add-btn" @click="addCastRow">
          <Plus :size="16" />
          <span>添加出场人物</span>
        </button>
      </div>

      <div class="form-group">
        <label>关联世界书（可选）</label>
        <div v-if="lorebook.length === 0" class="empty-hint">暂无可用世界书条目。</div>
        <div class="lore-list">
          <label v-for="e in lorebook" :key="e.id" class="lore-item">
            <input
              type="checkbox"
              :checked="lorebook_entry_ids.includes(e.id)"
              @change="toggleLoreEntry(e.id)"
            />
            <span>{{ e.name }}</span>
          </label>
        </div>
      </div>

      <div class="form-group">
        <label>标签（逗号分隔）</label>
        <input v-model="tags" type="text" placeholder="悬疑, 雾都" />
      </div>

      <button class="save-btn" type="submit" :disabled="!title.trim() || saving">
        <Loader2 v-if="saving" :size="16" class="spin" />
        <span>{{ saving ? '保存中...' : isEdit ? '保存修改' : '创建故事' }}</span>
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
.form-group textarea,
.form-group select {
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
.form-group textarea:focus,
.form-group select:focus { border-color: var(--color-primary); }
.form-group input::placeholder,
.form-group textarea::placeholder { color: var(--color-outline); }

.radio-row { display: flex; gap: 16px; flex-wrap: wrap; }
.radio-item { display: flex; align-items: center; gap: 6px; font-size: 14px; color: var(--color-on-surface); cursor: pointer; }

.cast-row { display: flex; gap: 8px; }
.cast-select { flex: 0 0 40%; }
.cast-role { flex: 1; }
.cast-intro { flex: 1; }

.del-btn {
  width: 38px;
  border-radius: 10px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-low);
  color: var(--color-on-surface-variant);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  flex-shrink: 0;
}
.del-btn:hover { color: #dc2626; border-color: #dc2626; }

.add-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 10px;
  border-radius: 10px;
  border: 1px dashed var(--color-outline-variant);
  background: none;
  color: var(--color-primary);
  font-size: 13px;
  font-weight: 600;
  font-family: var(--font-sans);
  cursor: pointer;
  transition: all 0.2s;
}
.add-btn:hover { border-color: var(--color-primary); }

.lore-list { display: flex; flex-direction: column; gap: 8px; max-height: 240px; overflow-y: auto; }
.lore-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-lowest);
  font-size: 13px;
  color: var(--color-on-surface);
  cursor: pointer;
}
.empty-hint { font-size: 12px; color: var(--color-outline); }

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
