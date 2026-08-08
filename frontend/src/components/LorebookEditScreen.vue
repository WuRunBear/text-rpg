<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { ArrowLeft, Loader2 } from 'lucide-vue-next';
import { createLorebookEntry, updateLorebookEntry, listLorebook } from '../services/lorebookService';

const props = defineProps<{ entryId?: string }>();

const emit = defineEmits<{
  back: [];
  saved: [];
  toast: [msg: string, type: 'success' | 'error'];
}>();

const isEdit = !!props.entryId;

const MACRO_HINT = '{{world}}';

const name = ref('');
const keys = ref('');
const content = ref('');
const enabled = ref(true);
const constant = ref(false);
const selective = ref(false);
const recursive = ref(false);
const priority = ref(0);
const insertion_order = ref(0);
const position = ref<'before_char' | 'after_char'>('after_char');
const loading = ref(false);
const saving = ref(false);

onMounted(async () => {
  if (!props.entryId) return;
  loading.value = true;
  try {
    const list = await listLorebook();
    const entry = list.find((e) => e.id === props.entryId);
    if (!entry) {
      emit('toast', '世界书条目不存在', 'error');
      return;
    }
    name.value = entry.name;
    keys.value = entry.keys.join(', ');
    content.value = entry.content;
    enabled.value = entry.enabled;
    constant.value = entry.constant;
    selective.value = entry.selective;
    recursive.value = entry.recursive;
    priority.value = entry.priority;
    insertion_order.value = entry.insertion_order;
    position.value = entry.position;
  } catch (err: any) {
    emit('toast', `加载条目失败：${err.message || '未知错误'}`, 'error');
  } finally {
    loading.value = false;
  }
});

function splitKeys(raw: string): string[] {
  return raw
    .split(/[,，]/)
    .map((s) => s.trim())
    .filter(Boolean);
}

async function handleSave() {
  saving.value = true;
  const payload = {
    name: name.value.trim(),
    keys: splitKeys(keys.value),
    content: content.value,
    enabled: enabled.value,
    constant: constant.value,
    selective: selective.value,
    recursive: recursive.value,
    priority: Number(priority.value) || 0,
    insertion_order: Number(insertion_order.value) || 0,
    position: position.value,
  };
  try {
    if (isEdit) {
      await updateLorebookEntry(props.entryId!, payload);
      emit('toast', '条目已更新', 'success');
    } else {
      await createLorebookEntry(payload);
      emit('toast', '条目已创建', 'success');
    }
    emit('saved');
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
      <span class="edit-title">{{ isEdit ? '编辑世界书条目' : '新建世界书条目' }}</span>
    </header>

    <div v-if="loading" class="edit-form">
      <div class="empty-state">
        <Loader2 :size="32" class="spin" />
        <p>加载中...</p>
      </div>
    </div>

    <form v-else class="edit-form" @submit.prevent="handleSave">
      <p class="edit-desc">关键词命中时，条目内容会按位置注入到上下文（{{ MACRO_HINT }}）。</p>

      <div class="form-group">
        <label>条目名称</label>
        <input v-model="name" type="text" placeholder="例如：主角的佩剑" />
      </div>

      <div class="form-group">
        <label>触发关键词（逗号分隔，支持 /正则/）</label>
        <input v-model="keys" type="text" placeholder="佩剑, 剑, /剑[鞘刃]/" />
      </div>

      <div class="form-group">
        <label>注入内容</label>
        <textarea v-model="content" placeholder="该条目被激活时注入到上下文的内容" rows="5"></textarea>
      </div>

      <div class="form-group">
        <label>匹配设置</label>
        <div class="option-row">
          <label class="check-item">
            <input type="checkbox" v-model="enabled" />
            <span>启用</span>
          </label>
          <label class="check-item">
            <input type="checkbox" v-model="constant" />
            <span>常驻（不依赖关键词）</span>
          </label>
          <label class="check-item">
            <input type="checkbox" v-model="selective" />
            <span>仅用户输入命中时激活</span>
          </label>
          <label class="check-item">
            <input type="checkbox" v-model="recursive" />
            <span>递归匹配</span>
          </label>
        </div>
      </div>

      <div class="form-group">
        <label>排序与优先级</label>
        <div class="row-2">
          <div class="sub-input">
            <span class="sub-label">插入序号</span>
            <input v-model.number="insertion_order" type="number" />
          </div>
          <div class="sub-input">
            <span class="sub-label">优先级</span>
            <input v-model.number="priority" type="number" />
          </div>
        </div>
      </div>

      <div class="form-group">
        <label>注入位置</label>
        <div class="option-row">
          <label class="check-item">
            <input type="radio" value="before_char" v-model="position" />
            <span>角色卡前</span>
          </label>
          <label class="check-item">
            <input type="radio" value="after_char" v-model="position" />
            <span>角色卡后</span>
          </label>
        </div>
      </div>

      <button class="save-btn" type="submit" :disabled="saving">
        <Loader2 v-if="saving" :size="16" class="spin" />
        <span>{{ saving ? '保存中...' : '保存条目' }}</span>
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

.form-group { display: flex; flex-direction: column; gap: 8px; }
.form-group label { font-size: 14px; font-weight: 600; color: var(--color-on-surface); }
.form-group input[type="text"],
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
.form-group input[type="text"]:focus,
.form-group textarea:focus { border-color: var(--color-primary); }
.form-group input[type="text"]::placeholder,
.form-group textarea::placeholder { color: var(--color-outline); }

.option-row { display: flex; flex-wrap: wrap; gap: 16px; }

.check-item {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 400;
  color: var(--color-on-surface);
}

.check-item input[type="checkbox"],
.check-item input[type="radio"] {
  accent-color: var(--color-primary);
  width: 16px;
  height: 16px;
  cursor: pointer;
}

.row-2 { display: flex; gap: 16px; }

.sub-input { flex: 1; display: flex; flex-direction: column; gap: 8px; }
.sub-label { font-size: 13px; color: var(--color-on-surface-variant); }
.sub-input input {
  width: 100%;
  padding: 12px 16px;
  border-radius: 12px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-lowest);
  font-size: 14px;
  color: var(--color-on-surface);
  font-family: var(--font-sans);
  outline: none;
  box-sizing: border-box;
}
.sub-input input:focus { border-color: var(--color-primary); }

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
