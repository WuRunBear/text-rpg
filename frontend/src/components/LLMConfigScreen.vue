<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { ArrowLeft, ChevronRight, Eye, EyeOff, CheckCircle, XCircle, Loader2, BookmarkPlus, Trash2, BookmarkCheck, Zap } from 'lucide-vue-next';
import type { LLMConfig } from '../services/llmService';
import { testConnection, saveQuickConfig, loadQuickConfigs, deleteQuickConfig, type NamedLLMConfig } from '../services/llmService';

const props = defineProps<{ initialConfig: LLMConfig | null }>();
const emit = defineEmits<{
  back: [];
  save: [config: LLMConfig];
}>();

const baseUrl = ref(props.initialConfig?.baseUrl || '');
const apiKey = ref(props.initialConfig?.apiKey || '');
const modelName = ref(props.initialConfig?.modelName || '');
const configName = ref('');
const showKey = ref(false);
const showDropdown = ref(false);
const testing = ref(false);
const testResult = ref<{ success: boolean; message: string } | null>(null);
const quickConfigs = ref<NamedLLMConfig[]>([]);
const showSavedList = ref(false);
const toastMsg = ref('');
const toastType = ref<'success' | 'error'>('success');
const showToast = ref(false);

function showToastMsg(msg: string, type: 'success' | 'error') {
  toastMsg.value = msg;
  toastType.value = type;
  showToast.value = true;
  setTimeout(() => { showToast.value = false; }, 2000);
}

onMounted(() => {
  quickConfigs.value = loadQuickConfigs();
});

const suffixes = [
  { label: '/v1/chat/completions', desc: 'OpenAI 标准' },
  { label: '/v1/messages', desc: 'Claude Messages API' },
  { label: '/v1', desc: '部分服务' },
  { label: '/chat/completions', desc: '无v1前缀' },
  { label: '/v1/chat', desc: '简化端点' },
];

function handleSuffix(suffix: string) {
  const trimmedUrl = baseUrl.value.replace(/\/+$/, '');
  const knownSuffix = suffixes
    .map((item) => item.label)
    .sort((a, b) => b.length - a.length)
    .find((label) => trimmedUrl.endsWith(label));
  const base = knownSuffix ? trimmedUrl.slice(0, -knownSuffix.length) : trimmedUrl;
  baseUrl.value = base.replace(/\/+$/, '') + suffix;
  showDropdown.value = false;
  testResult.value = null;
}

async function handleTest() {
  if (!baseUrl.value || !apiKey.value || !modelName.value) {
    testResult.value = { success: false, message: '请填写所有字段' };
    return;
  }
  testing.value = true;
  testResult.value = null;
  testResult.value = await testConnection({ baseUrl: baseUrl.value, apiKey: apiKey.value, modelName: modelName.value });
  testing.value = false;
}

function handleSave() {
  if (!baseUrl.value || !apiKey.value || !modelName.value) return;
  emit('save', { baseUrl: baseUrl.value, apiKey: apiKey.value, modelName: modelName.value });
}

function handleQuickSave() {
  if (!baseUrl.value || !apiKey.value || !modelName.value || !configName.value.trim()) {
    showToastMsg('请填写配置名称', 'error');
    return;
  }
  saveQuickConfig(
    { baseUrl: baseUrl.value, apiKey: apiKey.value, modelName: modelName.value },
    configName.value.trim()
  );
  quickConfigs.value = loadQuickConfigs();
  showToastMsg('已快捷保存配置', 'success');
  configName.value = '';
}

function handleSwitchConfig(config: NamedLLMConfig) {
  baseUrl.value = config.baseUrl;
  apiKey.value = config.apiKey;
  modelName.value = config.modelName;
  testResult.value = null;
  showSavedList.value = false;
  showToastMsg(`已切换到「${config.name}」`, 'success');
}

function handleDeleteConfig(e: Event, id: string) {
  e.stopPropagation();
  deleteQuickConfig(id);
  quickConfigs.value = loadQuickConfigs();
  showToastMsg('已删除配置', 'success');
}

function getDisplayUrl(url: string): string {
  try {
    const u = new URL(url);
    return u.hostname + (u.pathname !== '/' ? u.pathname : '');
  } catch {
    return url;
  }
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
      <p class="config-desc">输入你的AI模型API信息，支持 OpenAI 和 Claude 兼容接口。</p>

      <!-- API地址 -->
      <div class="form-group">
        <label>API 地址</label>
        <div class="input-with-btn">
          <input
            type="text"
            v-model="baseUrl"
            @input="testResult = null"
            placeholder="https://api.example.com/v1/chat/completions"
          />
          <div class="suffix-wrap">
            <button
              class="suffix-btn"
              @click="showDropdown = !showDropdown"
              :aria-expanded="showDropdown"
              aria-haspopup="listbox"
            >
              补全
              <ChevronRight :size="14" :class="{ rotated: showDropdown }" />
            </button>
            <div v-if="showDropdown" class="suffix-dropdown dropdown-animate">
              <button v-for="s in suffixes" :key="s.label" @click="handleSuffix(s.label)" class="suffix-item">
                <span class="suffix-label">{{ s.label }}</span>
                <span class="suffix-desc">{{ s.desc }}</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- API Key -->
      <div class="form-group">
        <label>API Key</label>
        <div class="input-with-icon">
          <input
            :type="showKey ? 'text' : 'password'"
            v-model="apiKey"
            @input="testResult = null"
            placeholder="sk-xxxxxxxxxxxxxxxx"
          />
          <button
            class="eye-btn"
            @click="showKey = !showKey"
            :aria-label="showKey ? '隐藏API Key' : '显示API Key'"
            :title="showKey ? '隐藏API Key' : '显示API Key'"
          >
            <EyeOff v-if="showKey" :size="18" />
            <Eye v-else :size="18" />
          </button>
        </div>
      </div>

      <!-- 模型名称 -->
      <div class="form-group">
        <label>模型名称</label>
        <input
          type="text"
          v-model="modelName"
          @input="testResult = null"
          placeholder="gpt-4o / claude-sonnet-4-20250514 / deepseek-chat"
        />
      </div>

      <!-- 快捷保存区 -->
      <div class="quick-save-section">
        <div class="quick-save-input-row">
          <input
            type="text"
            v-model="configName"
            placeholder="给配置起个名字，例如：我的GPT-4"
            class="config-name-input"
            @keyup.enter="handleQuickSave"
          />
          <button
            class="quick-save-btn"
            @click="handleQuickSave"
            :disabled="!baseUrl || !apiKey || !modelName || !configName.trim()"
          >
            <Zap :size="16" />
            <span>快速保存</span>
          </button>
        </div>
        <button class="toggle-saved-btn" @click="showSavedList = !showSavedList">
          <BookmarkCheck :size="14" />
          <span>已保存的配置</span>
          <span class="saved-count">{{ quickConfigs.length }}</span>
          <ChevronRight :size="14" :class="{ rotated: showSavedList }" />
        </button>
      </div>

      <!-- 已保存配置列表 -->
      <Transition name="slide-down">
        <div v-if="showSavedList && quickConfigs.length > 0" class="saved-configs-list">
          <div
            v-for="cfg in quickConfigs"
            :key="cfg.id"
            class="saved-config-card"
            @click="handleSwitchConfig(cfg)"
          >
            <div class="saved-config-info">
              <span class="saved-config-name">{{ cfg.name }}</span>
              <span class="saved-config-detail">{{ getDisplayUrl(cfg.baseUrl) }}</span>
              <span class="saved-config-model">{{ cfg.modelName }}</span>
            </div>
            <button class="delete-config-btn" @click="(e) => handleDeleteConfig(e, cfg.id)" title="删除">
              <Trash2 :size="14" />
            </button>
          </div>
        </div>
      </Transition>
      <Transition name="slide-down">
        <div v-if="showSavedList && quickConfigs.length === 0" class="no-saved-configs">
          <BookmarkPlus :size="20" />
          <span>暂无保存的配置</span>
        </div>
      </Transition>

      <!-- 测试连接 -->
      <button
        class="test-btn"
        @click="handleTest"
        :disabled="testing || !baseUrl || !apiKey || !modelName"
      >
        <Loader2 v-if="testing" :size="16" class="spin" />
        <span>{{ testing ? '测试中...' : '测试连接' }}</span>
      </button>

      <div v-if="testResult" class="test-result" :class="testResult.success ? 'result-success' : 'result-error'">
        <CheckCircle v-if="testResult.success" :size="16" />
        <XCircle v-else :size="16" />
        <span>{{ testResult.message }}</span>
      </div>

      <!-- 保存 -->
      <button
        class="save-btn"
        @click="handleSave"
        :disabled="!baseUrl || !apiKey || !modelName"
      >
        保存配置
      </button>
    </div>

    <!-- Toast -->
    <Transition name="toast-anim">
      <div v-if="showToast" class="config-toast" :class="toastType === 'success' ? 'toast-success' : 'toast-error'">
        {{ toastMsg }}
      </div>
    </Transition>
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

.input-with-btn { display: flex; gap: 8px; }
.input-with-btn input { flex: 1; }

.suffix-wrap { position: relative; }
.suffix-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 8px 12px;
  border-radius: 12px;
  border: 1px solid var(--outline-variant);
  background: var(--surface-container-lowest);
  color: var(--on-surface-variant);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  font-family: var(--font-sans);
  white-space: nowrap;
  height: 100%;
  transition: all 0.2s;
}
.suffix-btn:hover { background: var(--surface-container-low); }
.rotated { transform: rotate(90deg); transition: transform 0.2s; }

.suffix-dropdown {
  position: absolute;
  right: 0;
  top: calc(100% + 8px);
  background: var(--surface-container-lowest);
  border: 1px solid var(--outline-variant);
  border-radius: 12px;
  box-shadow: 0 12px 32px var(--shadow-lg);
  overflow: hidden;
  min-width: 220px;
  z-index: 50;
}
.suffix-item {
  display: flex;
  flex-direction: column;
  width: 100%;
  text-align: left;
  padding: 12px 16px;
  border: none;
  background: none;
  cursor: pointer;
  font-family: var(--font-sans);
  transition: background 0.2s;
}
.suffix-item:hover { background: var(--surface-container-low); }
.suffix-label { font-size: 13px; font-weight: 600; color: var(--on-surface); }
.suffix-desc { font-size: 11px; color: var(--outline); margin-top: 2px; }

.input-with-icon { position: relative; }
.input-with-icon input { padding-right: 44px; }
.eye-btn {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  cursor: pointer;
  color: var(--outline);
  display: flex;
  padding: 4px;
}
.eye-btn:hover { color: var(--on-surface); }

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

/* 快捷保存 */
.quick-save-section {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.quick-save-input-row {
  display: flex;
  gap: 8px;
}

.config-name-input {
  flex: 1;
  padding: 10px 14px;
  border-radius: 12px;
  border: 1px solid var(--outline-variant);
  background: var(--surface-container-lowest);
  font-size: 13px;
  color: var(--on-surface);
  font-family: var(--font-sans);
  outline: none;
  transition: border-color 0.2s;
}
.config-name-input:focus { border-color: var(--primary); }
.config-name-input::placeholder { color: var(--outline); }

.quick-save-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 14px;
  border-radius: 12px;
  border: 1px solid var(--primary);
  background: var(--primary);
  color: white;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: var(--font-sans);
  white-space: nowrap;
  transition: all 0.2s;
}
.quick-save-btn:hover { opacity: 0.85; }
.quick-save-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.toggle-saved-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 4px;
  background: none;
  border: none;
  cursor: pointer;
  font-size: 13px;
  color: var(--color-on-surface-variant);
  font-family: var(--font-sans);
  font-weight: 500;
}
.toggle-saved-btn:hover { color: var(--primary); }
.saved-count {
  background: var(--primary);
  color: white;
  border-radius: 50%;
  width: 18px;
  height: 18px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 700;
}
.toggle-saved-btn .rotated { transform: rotate(90deg); transition: transform 0.2s; }

/* 已保存配置列表 */
.saved-configs-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 240px;
  overflow-y: auto;
  padding-right: 2px;
}

.saved-config-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 14px;
  border-radius: 12px;
  border: 1px solid var(--outline-variant);
  background: var(--surface-container-low);
  cursor: pointer;
  transition: all 0.2s;
}
.saved-config-card:hover { border-color: var(--primary); background: var(--surface-container-lowest); }

.saved-config-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}
.saved-config-name { font-size: 14px; font-weight: 600; color: var(--on-surface); }
.saved-config-detail { font-size: 11px; color: var(--outline); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 300px; }
.saved-config-model { font-size: 12px; color: var(--primary); font-weight: 500; }

.delete-config-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--outline);
  padding: 6px;
  border-radius: 8px;
  display: flex;
  transition: all 0.2s;
  flex-shrink: 0;
}
.delete-config-btn:hover { color: #dc2626; background: rgba(220, 38, 38, 0.1); }

.no-saved-configs {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 16px;
  border-radius: 12px;
  border: 1px dashed var(--outline-variant);
  color: var(--outline);
  font-size: 13px;
  justify-content: center;
}

/* Toast */
.config-toast {
  position: fixed;
  bottom: 32px;
  left: 50%;
  transform: translateX(-50%);
  padding: 10px 20px;
  border-radius: 50px;
  font-size: 13px;
  font-weight: 600;
  z-index: 200;
  pointer-events: none;
  font-family: var(--font-sans);
  box-shadow: 0 4px 16px rgba(0,0,0,0.15);
}
.toast-success { background: var(--toast-success-bg); color: var(--toast-success-text); border: 1px solid var(--toast-success-border); }
.toast-error { background: var(--toast-error-bg); color: var(--toast-error-text); border: 1px solid var(--toast-error-border); }

/* 动画 */
.slide-down-enter-active { transition: all 0.25s ease-out; }
.slide-down-leave-active { transition: all 0.2s ease-in; }
.slide-down-enter-from, .slide-down-leave-to { opacity: 0; transform: translateY(-8px); max-height: 0; }
.slide-down-enter-to, .slide-down-leave-from { opacity: 1; transform: translateY(0); max-height: 300px; }

.toast-anim-enter-active { animation: toast-in 0.3s ease-out; }
.toast-anim-leave-active { animation: toast-in 0.2s ease-in reverse; }
@keyframes toast-in { from { opacity: 0; transform: translateX(-50%) translateY(10px); } to { opacity: 1; transform: translateX(-50%) translateY(0); } }
</style>
