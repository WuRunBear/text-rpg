<script setup lang="ts">
import { ref } from 'vue';
import { ArrowLeft, Loader2, Wand2, Plus, Trash2, Check } from 'lucide-vue-next';
import type { Npc, LorebookEntry, Story } from '../types';
import { importPrompt, createNpc } from '../services/npcService';
import { createLorebookEntry } from '../services/lorebookService';
import { createStory } from '../services/storyService';

const emit = defineEmits<{
  back: [];
  saved: [];
  toast: [msg: string, type: 'success' | 'error'];
}>();

const prompt = ref('');
const nameHint = ref('');
const extracting = ref(false);
const saving = ref(false);
const error = ref('');

const story = ref<Story | null>(null);
const cards = ref<Npc[]>([]);
const entries = ref<LorebookEntry[]>([]);

async function handleExtract() {
  if (!prompt.value.trim()) return;
  extracting.value = true;
  error.value = '';
  try {
    const result = await importPrompt(prompt.value.trim(), nameHint.value.trim());
    story.value = { ...result.story, cast: (result.story.cast ?? []).map((c) => ({ ...c })) };
    cards.value = result.npcs.map((c) => ({ ...c }));
    entries.value = result.lorebook.map((e) => ({ ...e }));
  } catch (err: any) {
    error.value = err.message || '提取失败';
  } finally {
    extracting.value = false;
  }
}

function reset() {
  story.value = null;
  cards.value = [];
  entries.value = [];
  error.value = '';
}

function splitList(raw: string): string[] {
  return raw
    .split(/[,，]/)
    .map((s) => s.trim())
    .filter(Boolean);
}

function addCard() {
  cards.value.push({
    id: '',
    name: '',
    role: '',
    description: '',
    personality: '',
    scenario: '',
    first_mes: '',
    mes_example: '',
    system_prompt: '',
    post_history_instructions: '',
    creator_notes: cards.value[0]?.creator_notes ?? '',
    alternate_greetings: [],
    tags: [],
    avatar_img: '',
    extensions: {},
  });
}

function removeCard(index: number) {
  cards.value.splice(index, 1);
}

function addEntry() {
  entries.value.push({
    id: '',
    name: '',
    keys: [],
    content: '',
    enabled: true,
    constant: false,
    selective: false,
    priority: 0,
    insertion_order: 0,
    position: 'after_char',
    recursive: false,
  });
}

function removeEntry(index: number) {
  entries.value.splice(index, 1);
}

async function handleCreate() {
  const validCards = cards.value.filter((c) => c.name.trim());
  if (validCards.length === 0) return;
  saving.value = true;
  try {
    let createdCards = 0;
    let createdEntries = 0;
    const createdNpcs: Npc[] = [];
    const createdLore: LorebookEntry[] = [];
    for (const c of validCards) {
      try {
        const npc = await createNpc({
          name: c.name.trim(),
          role: c.role ?? '',
          description: c.description,
          personality: c.personality,
          scenario: c.scenario,
          first_mes: c.first_mes,
          mes_example: c.mes_example,
          system_prompt: c.system_prompt,
          post_history_instructions: c.post_history_instructions,
          creator_notes: c.creator_notes,
          alternate_greetings: c.alternate_greetings ?? [],
          tags: c.tags ?? [],
          avatar_img: c.avatar_img ?? '',
          extensions: {},
        });
        createdNpcs.push(npc);
        createdCards += 1;
      } catch (err: any) {
        emit('toast', `NPC「${c.name}」创建失败：${err.message || '未知错误'}`, 'error');
      }
    }
    for (const entry of entries.value) {
      const name = entry.name.trim();
      if (!name) continue;
      try {
        const created = await createLorebookEntry({
          name,
          keys: splitList(entry.keys.join(', ')),
          content: entry.content,
          enabled: entry.enabled,
          constant: entry.constant,
          selective: entry.selective,
          priority: entry.priority ?? 0,
          insertion_order: entry.insertion_order ?? 0,
          position: entry.position,
          recursive: entry.recursive,
        });
        createdLore.push(created);
        createdEntries += 1;
      } catch (err: any) {
        emit('toast', `世界书条目「${name}」创建失败：${err.message || '未知错误'}`, 'error');
      }
    }

    let storyTitle = '';
    if (story.value) {
      const npcNameMap = new Map(createdNpcs.map((n) => [n.name, n.id]));
      const loreNameMap = new Map(createdLore.map((e) => [e.name, e.id]));
      const cast = (story.value.cast ?? [])
        .map((c, i) => ({
          npc_id: createdNpcs[i]?.id ?? npcNameMap.get(c.npc_id) ?? '',
          role: c.role ?? '',
          intro: c.intro ?? '',
        }))
        .filter((c) => c.npc_id);
      const lorebook_entry_ids = (story.value.lorebook_entry_ids ?? [])
        .map((n) => loreNameMap.get(n) ?? '')
        .filter((id): id is string => Boolean(id));
      try {
        const created = await createStory({
          title: story.value.title.trim() || '未命名故事',
          mode: story.value.mode,
          viewpoint: story.value.viewpoint,
          genre: story.value.genre,
          world_setting: story.value.world_setting,
          style: story.value.style,
          opening: story.value.opening,
          protagonist: story.value.protagonist,
          system_prompt: story.value.system_prompt,
          post_history_instructions: story.value.post_history_instructions,
          cast,
          lorebook_entry_ids,
          tags: story.value.tags ?? [],
        });
        storyTitle = created.title;
      } catch (err: any) {
        emit('toast', `故事创建失败：${err.message || '未知错误'}`, 'error');
      }
    }

    emit(
      'toast',
      `已创建故事《${storyTitle || '未命名故事'}》、${createdCards} 个 NPC${createdEntries ? `、世界书 ${createdEntries} 条` : ''}`,
      'success'
    );
    emit('saved');
  } catch (err: any) {
    emit('toast', `创建失败：${err.message || '未知错误'}`, 'error');
  } finally {
    saving.value = false;
  }
}
</script>

<template>
  <main class="import-screen parchment-grain">
    <header class="import-header glass-vessel">
      <button class="icon-btn" @click="emit('back')" aria-label="返回" title="返回">
        <ArrowLeft :size="20" />
      </button>
      <span class="import-title">从提示词导入</span>
    </header>

    <div class="import-content">
      <p class="import-desc">粘贴已有的角色扮演设定提示词（可包含多个角色与整体世界观），AI 会自动拆分为故事框架、NPC（每个角色一个）与世界书条目（世界观/关系/地点等），确认后可创建。</p>

      <!-- 输入阶段 -->
      <template v-if="!cards.length">
        <div class="form-group">
          <label>设定提示词 <span class="required">*</span></label>
          <textarea
            v-model="prompt"
            placeholder="粘贴 systemPrompt / 设定全文..."
            rows="10"
          ></textarea>
        </div>

        <div class="form-group">
          <label>角色名称提示（选填）</label>
          <input v-model="nameHint" type="text" placeholder="例如：张雪峰" />
        </div>

        <button class="extract-btn" :disabled="!prompt.trim() || extracting" @click="handleExtract">
          <Loader2 v-if="extracting" :size="18" class="spin" />
          <Wand2 v-else :size="18" />
          <span>{{ extracting ? 'AI 解析中...' : '提取 NPC 与世界书' }}</span>
        </button>

        <div v-if="error" class="error-box">
          <p>{{ error }}</p>
          <button class="retry-btn" @click="handleExtract">重试</button>
        </div>
      </template>

      <!-- 预览阶段 -->
      <template v-else>
        <div class="preview-actions">
          <button class="back-btn" @click="reset">
            <ArrowLeft :size="16" />
            <span>重新输入</span>
          </button>
        </div>

        <div v-if="story" class="preview-section">
          <div class="section-header">
            <h3 class="section-title">故事框架</h3>
          </div>
          <div class="form-group">
            <label>故事标题</label>
            <input v-model="story.title" type="text" placeholder="未命名故事" class="entry-name" />
          </div>
          <div class="option-row">
            <label class="check-item">
              <input type="radio" value="novel" v-model="story.mode" />
              <span>小说续写</span>
            </label>
            <label class="check-item">
              <input type="radio" value="rpg" v-model="story.mode" />
              <span>文字冒险 RPG</span>
            </label>
            <label class="check-item">
              <input type="radio" value="protagonist" v-model="story.viewpoint" />
              <span>主角视角</span>
            </label>
            <label class="check-item">
              <input type="radio" value="director" v-model="story.viewpoint" />
              <span>导演视角</span>
            </label>
          </div>
          <div class="form-group">
            <label>题材</label>
            <input v-model="story.genre" type="text" placeholder="悬疑、玄幻..." />
          </div>
          <div class="form-group">
            <label>文风</label>
            <input v-model="story.style" type="text" placeholder="冷峻克制、诙谐轻松..." />
          </div>
          <div class="form-group">
            <label>世界观</label>
            <textarea v-model="story.world_setting" rows="4"></textarea>
          </div>
          <div class="form-group">
            <label>主角（rpg 模式）</label>
            <input v-model="story.protagonist" type="text" placeholder="主角名" />
          </div>
          <div class="form-group">
            <label>开场</label>
            <textarea v-model="story.opening" rows="3"></textarea>
          </div>
        </div>

        <div class="preview-section">
          <div class="section-header">
            <h3 class="section-title">NPC（{{ cards.length }} 个）</h3>
            <button class="add-entry-btn" @click="addCard">
              <Plus :size="16" />
              <span>添加 NPC</span>
            </button>
          </div>

          <div v-if="cards.length === 0" class="empty-hint">未检测到 NPC，可手动添加。</div>

          <div v-for="(c, ci) in cards" :key="ci" class="card-block">
            <div class="entry-header">
              <span class="card-index">NPC {{ ci + 1 }}</span>
              <input v-model="c.name" type="text" placeholder="人物名称" class="entry-name" />
              <button class="del-btn" @click="removeCard(ci)" aria-label="删除" title="删除">
                <Trash2 :size="16" />
              </button>
            </div>
            <div class="form-group">
              <label>人物描述</label>
              <textarea v-model="c.description" rows="2"></textarea>
            </div>
            <div class="form-group">
              <label>性格与台词风格</label>
              <textarea v-model="c.personality" rows="5"></textarea>
            </div>
            <div class="form-group">
              <label>场景设定</label>
              <textarea v-model="c.scenario" rows="3"></textarea>
            </div>
            <div class="form-group">
              <label>开场白</label>
              <textarea v-model="c.first_mes" rows="2"></textarea>
            </div>
            <div class="form-group">
              <label>标签（逗号分隔）</label>
              <input type="text" :value="(c.tags || []).join(', ')" @input="c.tags = ($event.target as HTMLInputElement).value.split(/[,，]/).map((s: string) => s.trim()).filter(Boolean)" />
            </div>
            <details class="advanced">
              <summary>高级字段（system_prompt / 历史末尾指令 / 示例对话）</summary>
              <div class="form-group">
                <label>system_prompt</label>
                <textarea v-model="c.system_prompt" rows="3"></textarea>
              </div>
              <div class="form-group">
                <label>post_history_instructions</label>
                <textarea v-model="c.post_history_instructions" rows="2"></textarea>
              </div>
              <div class="form-group">
                <label>示例对话</label>
                <textarea v-model="c.mes_example" rows="3"></textarea>
              </div>
            </details>
          </div>
        </div>

        <div class="preview-section">
          <div class="section-header">
            <h3 class="section-title">世界书（{{ entries.length }} 条）</h3>
            <button class="add-entry-btn" @click="addEntry">
              <Plus :size="16" />
              <span>添加条目</span>
            </button>
          </div>

          <div v-if="entries.length === 0" class="empty-hint">未检测到可拆分的世界设定。</div>

          <div v-for="(entry, i) in entries" :key="i" class="entry-card">
            <div class="entry-header">
              <label class="switch" :title="entry.enabled ? '点击停用' : '点击启用'">
                <input type="checkbox" v-model="entry.enabled" />
                <span class="slider"></span>
              </label>
              <input v-model="entry.name" type="text" placeholder="条目名称" class="entry-name" />
              <button class="del-btn" @click="removeEntry(i)" aria-label="删除" title="删除">
                <Trash2 :size="16" />
              </button>
            </div>
            <div class="form-group">
              <label>触发关键词（逗号分隔）</label>
              <input
                type="text"
                placeholder="神州大陆, 修仙者"
                :value="(entry.keys || []).join(', ')"
                @input="entry.keys = ($event.target as HTMLInputElement).value.split(/[,，]/).map((s: string) => s.trim()).filter(Boolean)"
              />
            </div>
            <div class="form-group">
              <label>内容</label>
              <textarea v-model="entry.content" rows="3"></textarea>
            </div>
            <div class="option-row">
              <label class="check-item">
                <input type="checkbox" v-model="entry.constant" />
                <span>常驻</span>
              </label>
              <label class="check-item">
                <input type="checkbox" v-model="entry.selective" />
                <span>选择性</span>
              </label>
              <label class="check-item">
                <input type="radio" value="before_char" v-model="entry.position" />
                <span>前置</span>
              </label>
              <label class="check-item">
                <input type="radio" value="after_char" v-model="entry.position" />
                <span>后置</span>
              </label>
            </div>
          </div>
        </div>

        <button
          class="create-btn"
          :disabled="saving || !cards.some((c) => c.name.trim())"
          @click="handleCreate"
        >
          <Loader2 v-if="saving" :size="18" class="spin" />
          <Check v-else :size="18" />
          <span>
            {{
              saving
                ? '创建中...'
                : `创建故事 + ${cards.filter((c) => c.name.trim()).length} 个 NPC + ${entries.filter((e) => e.name.trim()).length} 条世界书`
            }}
          </span>
        </button>
      </template>
    </div>
  </main>
</template>

<style scoped>
.import-screen {
  width: 100%;
  min-height: 100vh;
  background: var(--color-background);
}

.import-header {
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

.import-title {
  font-family: var(--font-headline);
  font-size: 20px;
  font-weight: 600;
  color: var(--color-on-surface);
}

.import-content {
  max-width: 620px;
  margin: 0 auto;
  padding: 80px 20px 48px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.import-desc {
  font-size: 13px;
  color: var(--color-on-surface-variant);
  line-height: 1.6;
}

.card-block {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 16px;
  border-radius: 12px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-lowest);
}

.card-index {
  font-size: 12px;
  font-weight: 700;
  color: var(--color-primary);
  padding: 4px 10px;
  border-radius: 50px;
  background: var(--color-primary-container);
  flex-shrink: 0;
}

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

.required { color: #dc2626; }

.extract-btn {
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
.extract-btn:hover { box-shadow: 0 4px 16px var(--shadow-lg); }
.extract-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.error-box {
  padding: 16px;
  border-radius: 12px;
  border: 1px solid var(--toast-error-border, #fecaca);
  background: var(--toast-error-bg, #fef2f2);
  color: var(--toast-error-text, #dc2626);
  font-size: 13px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.error-box p { margin: 0; line-height: 1.5; }
.retry-btn {
  padding: 8px 16px;
  border-radius: 10px;
  border: 1px solid currentColor;
  background: none;
  color: inherit;
  font-size: 13px;
  font-weight: 600;
  font-family: var(--font-sans);
  cursor: pointer;
  flex-shrink: 0;
}

.preview-actions { display: flex; }
.back-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border-radius: 50px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-low);
  color: var(--color-on-surface-variant);
  font-size: 13px;
  font-weight: 600;
  font-family: var(--font-sans);
  cursor: pointer;
  transition: all 0.2s;
}
.back-btn:hover { color: var(--color-primary); border-color: var(--color-primary); }

.preview-section {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 20px;
  border-radius: 16px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-low);
}

.section-title { font-size: 16px; font-weight: 700; color: var(--color-on-surface); margin: 0; }

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.add-entry-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border-radius: 50px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-lowest);
  color: var(--color-primary);
  font-size: 13px;
  font-weight: 600;
  font-family: var(--font-sans);
  cursor: pointer;
  transition: all 0.2s;
}
.add-entry-btn:hover { border-color: var(--color-primary); }

.empty-hint { font-size: 13px; color: var(--color-outline); }

.entry-card {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 16px;
  border-radius: 12px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-lowest);
}

.entry-header { display: flex; align-items: center; gap: 12px; }

.entry-name {
  flex: 1;
  padding: 10px 14px;
  border-radius: 10px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-lowest);
  font-size: 14px;
  font-weight: 600;
  color: var(--color-on-surface);
  font-family: var(--font-sans);
  outline: none;
}
.entry-name:focus { border-color: var(--color-primary); }

.switch { position: relative; display: inline-block; width: 42px; height: 24px; flex-shrink: 0; }
.switch input { opacity: 0; width: 0; height: 0; }
.slider {
  position: absolute;
  inset: 0;
  border-radius: 50px;
  background: var(--color-outline-variant);
  cursor: pointer;
  transition: background 0.2s;
}
.slider::before {
  content: '';
  position: absolute;
  width: 18px;
  height: 18px;
  left: 3px;
  top: 3px;
  border-radius: 50%;
  background: #fff;
  transition: transform 0.2s;
}
.switch input:checked + .slider { background: var(--color-primary); }
.switch input:checked + .slider::before { transform: translateX(18px); }

.del-btn {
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
  flex-shrink: 0;
}
.del-btn:hover { color: #dc2626; border-color: #dc2626; }

.option-row { display: flex; flex-wrap: wrap; gap: 16px; }
.check-item {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 400;
  color: var(--color-on-surface);
}
.check-item input[type="checkbox"],
.check-item input[type="radio"] {
  accent-color: var(--color-primary);
  width: 15px;
  height: 15px;
  cursor: pointer;
}

.advanced {
  border: 1px solid var(--color-outline-variant);
  border-radius: 12px;
  padding: 12px 16px;
}
.advanced summary {
  cursor: pointer;
  font-size: 13px;
  font-weight: 600;
  color: var(--color-on-surface-variant);
}
.advanced .form-group { margin-top: 12px; }

.create-btn {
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
.create-btn:hover { box-shadow: 0 4px 16px var(--shadow-lg); }
.create-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.spin { animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
