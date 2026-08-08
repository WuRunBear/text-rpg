<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { ArrowLeft, Loader2 } from 'lucide-vue-next';
import { getProfile, updateProfile } from '../services/profileService';

const emit = defineEmits<{
  back: [];
  toast: [msg: string, type: 'success' | 'error'];
}>();

const MACRO_HINT = '{{persona}}';

const name = ref('');
const persona = ref('');
const loading = ref(true);
const saving = ref(false);

onMounted(async () => {
  loading.value = true;
  try {
    const profile = await getProfile();
    name.value = profile.name;
    persona.value = profile.persona;
  } catch (err: any) {
    emit('toast', `加载失败：${err.message || '未知错误'}`, 'error');
  } finally {
    loading.value = false;
  }
});

async function handleSave() {
  saving.value = true;
  try {
    await updateProfile({ name: name.value.trim() || '用户', persona: persona.value });
    emit('toast', 'Persona 已保存', 'success');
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
      <span class="edit-title">Persona 设置</span>
    </header>

    <div v-if="loading" class="edit-form">
      <div class="empty-state">
        <Loader2 :size="32" class="spin" />
        <p>加载中...</p>
      </div>
    </div>

    <form v-else class="edit-form" @submit.prevent="handleSave">
      <p class="edit-desc">你的角色人设会以 {{ MACRO_HINT }} 渲染进每个会话的上下文。会话创建后可单独覆盖。</p>

      <div class="form-group">
        <label>你的称呼</label>
        <input v-model="name" type="text" placeholder="例如：小明" />
      </div>

      <div class="form-group">
        <label>角色人设 persona</label>
        <textarea
          v-model="persona"
          placeholder="例如：你是一位大学生，性格开朗，说话随意，喜欢用表情符号。"
          rows="6"
        ></textarea>
      </div>

      <button class="save-btn" type="submit" :disabled="saving">
        <Loader2 v-if="saving" :size="16" class="spin" />
        <span>{{ saving ? '保存中...' : '保存' }}</span>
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
