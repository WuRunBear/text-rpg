<script setup lang="ts">
import { ref } from 'vue';
import { ArrowLeft, CheckCircle, XCircle, Loader2 } from 'lucide-vue-next';
import type { LLMConfig } from '../services/llmService';
import { testConnection } from '../services/llmService';

const props = defineProps<{ initialConfig: LLMConfig | null }>();
const emit = defineEmits<{
  back: [];
  save: [config: LLMConfig];
}>();

const COMMON_MODELS = [
  'deepseek-chat',
  'deepseek-reasoner',
  'gpt-4o',
  'gpt-4o-mini',
  'claude-sonnet-4-20250514',
  'qwen-plus',
  'glm-4',
];

const modelName = ref(props.initialConfig?.modelName || '');
const testing = ref(false);
const testResult = ref<{ success: boolean; message: string } | null>(null);

async function handleTest() {
  testing.value = true;
  testResult.value = null;
  testResult.value = await testConnection();
  testing.value = false;
}

function handleSave() {
  if (!modelName.value.trim()) return;
  emit('save', { modelName: modelName.value.trim() });
}
</script>

<template>
  <main class="config-screen parchment-grain">
    <header class="config-header glass-vessel">
      <button class="icon-btn" @click="emit('back')" aria-label="返回" title="返回">
        <ArrowLeft :size="20" />
      </button>
      <span class="config-title">配置AI模型</span>
    </header>

    <div class="config-form">
      <p class="config-desc">API 密钥由后端统一管理，无需在此填写。选择或输入模型名称即可开始对话。</p>

      <!-- 模型名称 -->
      <div class="form-group">
        <label>模型名称</label>
        <input
          type="text"
          v-model="modelName"
          @input="testResult = null"
          placeholder="deepseek-chat"
          list="common-models"
        />
        <datalist id="common-models">
          <option v-for="m in COMMON_MODELS" :key="m" :value="m"></option>
        </datalist>
      </div>

      <!-- 常用模型快捷选择 -->
      <div class="model-chips">
        <button
          v-for="m in COMMON_MODELS"
          :key="m"
          class="model-chip"
          :class="{ active: modelName === m }"
          @click="modelName = m; testResult = null"
        >
          {{ m }}
        </button>
      </div>

      <!-- 测试连接 -->
      <button class="test-btn" @click="handleTest" :disabled="testing">
        <Loader2 v-if="testing" :size="16" class="spin" />
        <span>{{ testing ? '测试中...' : '测试连接' }}</span>
      </button>

      <div v-if="testResult" class="test-result" :class="testResult.success ? 'result-success' : 'result-error'">
        <CheckCircle v-if="testResult.success" :size="16" />
        <XCircle v-else :size="16" />
        <span>{{ testResult.message }}</span>
      </div>

      <!-- 保存 -->
      <button class="save-btn" @click="handleSave" :disabled="!modelName.trim()">
        保存配置
      </button>
    </div>
  </main>
</template>

<style scoped>
.config-screen {
  width: 100%;
  min-height: 100vh;
  background: var(--color-background);
}

.config-header {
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

.config-form {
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

.config-title {
  font-family: var(--font-headline);
  font-size: 20px;
  font-weight: 600;
  color: var(--color-on-surface);
}

.config-desc {
  font-size: 14px;
  color: var(--color-on-surface-variant);
  line-height: 1.6;
}

.form-group { display: flex; flex-direction: column; gap: 8px; }
.form-group label { font-size: 14px; font-weight: 600; color: var(--on-surface); }
.form-group input {
  width: 100%;
  padding: 12px 16px;
  border-radius: 12px;
  border: 1px solid var(--outline-variant);
  background: var(--surface-container-lowest);
  font-size: 14px;
  color: var(--on-surface);
  font-family: var(--font-sans);
  outline: none;
  transition: border-color 0.2s;
}
.form-group input:focus { border-color: var(--primary); }
.form-group input::placeholder { color: var(--outline); }

.model-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.model-chip {
  padding: 8px 14px;
  border-radius: 50px;
  border: 1px solid var(--outline-variant);
  background: var(--surface-container-lowest);
  color: var(--on-surface-variant);
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  font-family: var(--font-sans);
  transition: all 0.2s;
}
.model-chip:hover { border-color: var(--primary); color: var(--primary); }
.model-chip.active {
  background: var(--primary);
  border-color: var(--primary);
  color: white;
}

.test-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px;
  border-radius: 12px;
  border: 1px solid var(--outline-variant);
  background: var(--surface-container-lowest);
  color: var(--on-surface);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  font-family: var(--font-sans);
  transition: all 0.2s;
}
.test-btn:hover { background: var(--surface-container-low); }
.test-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.spin { animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

.test-result {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  border-radius: 12px;
  font-size: 14px;
}
.result-success { background: var(--toast-success-bg); color: var(--toast-success-text); border: 1px solid var(--toast-success-border); }
.result-error { background: var(--toast-error-bg); color: var(--toast-error-text); border: 1px solid var(--toast-error-border); }

.save-btn {
  padding: 14px;
  border-radius: 12px;
  border: none;
  background: linear-gradient(135deg, var(--primary), #a08c6a);
  color: white;
  font-size: 15px;
  font-weight: 700;
  cursor: pointer;
  font-family: var(--font-sans);
  transition: all 0.2s;
}
.save-btn:hover { opacity: 0.9; }
.save-btn:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
