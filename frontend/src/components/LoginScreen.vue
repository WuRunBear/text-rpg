<script setup lang="ts">
import { ref, inject, type Ref } from 'vue';
import { Sparkles, Sun, Moon, LogIn, Loader2 } from 'lucide-vue-next';
import { login } from '../services/authService';

const emit = defineEmits<{ login: [username: string] }>();

const theme = inject<Ref<'light' | 'dark'>>('theme')!;
const toggleTheme = inject<() => void>('toggleTheme')!;

const username = ref('');
const password = ref('');
const loading = ref(false);
const error = ref('');

async function handleLogin() {
  if (!username.value.trim() || !password.value) {
    error.value = '请输入用户名和密码';
    return;
  }
  loading.value = true;
  error.value = '';
  try {
    const data = await login(username.value.trim(), password.value);
    emit('login', data.username);
  } catch (err: any) {
    error.value = err?.message || '登录失败';
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <main class="login-screen parchment-grain">
    <!-- 主题切换按钮 -->
    <button class="theme-toggle" @click="toggleTheme" :title="theme === 'dark' ? '切换浅色' : '切换深色'">
      <Sun v-if="theme === 'dark'" :size="20" />
      <Moon v-else :size="20" />
    </button>

    <div class="login-content">
      <div class="brand-section">
        <div class="logo-circle">
          <Sparkles :size="40" class="logo-icon" />
        </div>
        <h1 class="brand-name">灵境奥秘</h1>
        <p class="brand-tagline">CELESTIAL ARCANE</p>
      </div>

      <form class="login-card glass-vessel" @submit.prevent="handleLogin">
        <div class="form-group">
          <label>用户名</label>
          <input
            type="text"
            v-model="username"
            placeholder="admin"
            autocomplete="username"
          />
        </div>
        <div class="form-group">
          <label>密码</label>
          <input
            type="password"
            v-model="password"
            placeholder="请输入密码"
            autocomplete="current-password"
          />
        </div>

        <p v-if="error" class="error-text">{{ error }}</p>

        <button class="login-button tarot-gradient" type="submit" :disabled="loading">
          <Loader2 v-if="loading" :size="18" class="spin" />
          <LogIn v-else :size="18" />
          <span>{{ loading ? '登录中...' : '登录' }}</span>
        </button>
      </form>
    </div>

    <!-- 装饰元素 -->
    <div class="magic-circle circle-1"></div>
    <div class="magic-circle circle-2"></div>
  </main>
</template>

<style scoped>
.login-screen {
  min-height: 100vh;
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
  padding: 24px;
}

.theme-toggle {
  position: fixed;
  top: 24px;
  right: 24px;
  z-index: 50;
  width: 44px;
  height: 44px;
  border-radius: 50%;
  border: 1px solid var(--color-outline-variant);
  background: var(--color-surface);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: var(--color-on-surface-variant);
  transition: all 0.3s;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.theme-toggle:hover {
  color: var(--color-primary);
  border-color: var(--color-primary);
  transform: rotate(20deg);
}

.login-content {
  position: relative;
  z-index: 10;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  max-width: 400px;
  width: 100%;
}

.brand-section {
  margin-bottom: 32px;
}

.logo-circle {
  width: 88px;
  height: 88px;
  border-radius: 50%;
  background: var(--tarot-gradient);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 20px;
  box-shadow: 0 16px 32px rgba(119, 90, 25, 0.2);
}

.logo-icon {
  color: white;
}

.brand-name {
  font-family: var(--font-headline);
  font-size: 32px;
  font-weight: 700;
  color: var(--color-on-surface);
  margin-bottom: 4px;
  letter-spacing: 0.02em;
}

.brand-tagline {
  font-family: var(--font-label);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.3em;
  text-transform: uppercase;
  color: var(--color-primary);
  opacity: 0.8;
}

.login-card {
  width: 100%;
  padding: 28px;
  border-radius: 20px;
  border: 1px solid var(--color-outline-variant);
  display: flex;
  flex-direction: column;
  gap: 16px;
  text-align: left;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.08);
}

.form-group { display: flex; flex-direction: column; gap: 8px; }
.form-group label { font-size: 14px; font-weight: 600; color: var(--color-on-surface); }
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
.form-group input:focus { border-color: var(--color-primary); }
.form-group input::placeholder { color: var(--outline); }

.error-text {
  font-size: 13px;
  color: var(--toast-error-text);
  background: var(--toast-error-bg);
  border: 1px solid var(--toast-error-border);
  padding: 10px 14px;
  border-radius: 10px;
}

.login-button {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 14px;
  border-radius: 12px;
  border: none;
  color: white;
  font-family: var(--font-label);
  font-size: 15px;
  font-weight: 700;
  letter-spacing: 0.06em;
  cursor: pointer;
  box-shadow: 0 8px 20px rgba(119, 90, 25, 0.3);
  transition: all 0.3s;
}
.login-button:hover { opacity: 0.92; transform: translateY(-1px); }
.login-button:disabled { opacity: 0.6; cursor: not-allowed; }
.spin { animation: spin 1s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }

/* 装饰光圈 */
.magic-circle {
  position: absolute;
  border-radius: 50%;
  pointer-events: none;
  animation: pulse-circle 8s ease-in-out infinite;
}

.circle-1 {
  width: 400px;
  height: 400px;
  top: -100px;
  right: -100px;
  opacity: 0.3;
}

.circle-2 {
  width: 300px;
  height: 300px;
  bottom: -80px;
  left: -80px;
  opacity: 0.2;
  animation-delay: -4s;
}

@keyframes pulse-circle {
  0%, 100% { transform: scale(1); opacity: 0.2; }
  50% { transform: scale(1.1); opacity: 0.3; }
}

@media (max-width: 480px) {
  .login-card { padding: 20px; }
}
</style>
