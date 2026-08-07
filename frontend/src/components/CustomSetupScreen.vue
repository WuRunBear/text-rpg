<script setup lang="ts">
import { ref } from 'vue';
import { ArrowLeft, Upload } from 'lucide-vue-next';

const emit = defineEmits<{
  back: [];
  start: [name: string, desc: string, fileContent: string];
}>();

const name = ref('');
const desc = ref('');
const fileContent = ref('');
const fileName = ref('');
const fileInput = ref<HTMLInputElement | null>(null);

function handleFile(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = (ev) => {
    fileContent.value = ev.target?.result as string;
    fileName.value = file.name;
  };
  reader.readAsText(file);
}

function handleStart() {
  if (!name.value.trim()) return;
  emit('start', name.value.trim(), desc.value.trim(), fileContent.value);
}
</script>

<template>
  <main class="custom-screen parchment-grain">
    <header class="custom-header glass-vessel">
      <button class="icon-btn" @click="emit('back')" aria-label="返回" title="返回">
        <ArrowLeft :size="20" />
      </button>
      <span class="custom-title">自定义角色</span>
    </header>

    <div class="custom-form">
      <p class="custom-desc">定义你的专属AI角色。输入角色信息，或上传素材文件。</p>

      <div class="form-group">
        <label>角色名称 <span class="required">*</span></label>
        <input v-model="name" type="text" placeholder="例如：诸葛亮、巴菲特、爱因斯坦..." />
      </div>

      <div class="form-group">
        <label>角色描述（选填）</label>
        <textarea
          v-model="desc"
          placeholder="描述角色的背景、性格、说话风格等..."
          rows="4"
        ></textarea>
      </div>

      <div class="form-group">
        <label>上传素材（选填）</label>
        <input ref="fileInput" type="file" accept=".txt,.md,.text" @change="handleFile" class="file-hidden" />
        <button class="upload-area" @click="fileInput?.click()">
          <Upload :size="24" />
          <span v-if="fileName">已选择：{{ fileName }}</span>
          <span v-else>点击上传 .txt 或 .md 文件</span>
          <span v-if="fileContent" class="file-info">({{ fileContent.length }} 字符)</span>
        </button>
      </div>

      <button class="start-btn" @click="handleStart" :disabled="!name.trim()">
        开始对话
      </button>
    </div>
  </main>
</template>

<style scoped>
.custom-screen {
  width: 100%;
  min-height: 100vh;
  background: var(--color-background);
}

.custom-header {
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

.custom-form {
  max-width: 560px;
  margin: 0 auto;
  padding: 80px 20px 40px;
  display: flex;
  flex-direction: column;
  gap: 24px;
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

.icon-btn:hover {
  background: var(--color-outline-variant);
}

.custom-title {
  font-family: var(--font-headline);
  font-size: 20px;
  font-weight: 600;
  color: var(--color-on-surface);
}

.custom-desc {
  font-size: 14px;
  color: var(--color-on-surface-variant);
  line-height: 1.6;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-group label {
  font-size: 14px;
  font-weight: 600;
  color: var(--color-on-surface);
}

.required {
  color: #dc2626;
}

.form-group input[type="text"],
.form-group textarea {
  width: 100%;
  padding: 12px 16px;
  border-radius: 12px;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface-container-low);
  font-size: 14px;
  color: var(--color-on-surface);
  font-family: var(--font-sans);
  outline: none;
  transition: border-color 0.2s;
  resize: vertical;
}

.form-group input:focus,
.form-group textarea:focus {
  border-color: var(--custom-primary);
}

.form-group input::placeholder,
.form-group textarea::placeholder {
  color: var(--color-outline);
}

.file-hidden { display: none; }

.upload-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 32px;
  border: 2px dashed var(--color-outline-variant);
  border-radius: 16px;
  background: none;
  cursor: pointer;
  color: var(--color-on-surface-variant);
  font-size: 14px;
  font-family: var(--font-sans);
  transition: all 0.2s;
  width: 100%;
}

.upload-area:hover {
  background: var(--color-surface-container-low);
}

.file-info {
  font-size: 11px;
  color: var(--color-outline);
}

.start-btn {
  padding: 14px;
  border-radius: 12px;
  border: none;
  background: linear-gradient(135deg, var(--custom-primary), #9f7aea);
  color: white;
  font-size: 15px;
  font-weight: 700;
  cursor: pointer;
  font-family: var(--font-sans);
  transition: all 0.2s;
}
.start-btn:hover { opacity: 0.9; }
.start-btn:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
