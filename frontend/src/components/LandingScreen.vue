<script setup lang="ts">
import { inject, type Ref } from 'vue';
import { Sparkles, Sun, Moon } from 'lucide-vue-next';

const emit = defineEmits<{ start: [] }>();

const theme = inject<Ref<'light' | 'dark'>>('theme')!;
const toggleTheme = inject<() => void>('toggleTheme')!;
</script>

<template>
  <main class="landing-screen parchment-grain">
    <!-- 主题切换按钮 -->
    <button class="theme-toggle" @click="toggleTheme" :title="theme === 'dark' ? '切换浅色' : '切换深色'">
      <Sun v-if="theme === 'dark'" :size="20" />
      <Moon v-else :size="20" />
    </button>

    <div class="landing-content">
      <!-- Logo和品牌 -->
      <div class="brand-section">
        <div class="logo-circle">
          <Sparkles :size="48" class="logo-icon" />
        </div>
        <h1 class="brand-name">灵境奥秘</h1>
        <p class="brand-tagline">CELESTIAL ARCANE</p>
      </div>

      <!-- 欢迎文字 -->
      <div class="welcome-text">
        <p>踏入无限可能的领域</p>
        <p class="subtitle">让星辰照亮你的数字旅程</p>
      </div>

      <!-- CTA按钮 -->
      <button class="start-button tarot-gradient" @click="emit('start')">
        开始探索
      </button>
    </div>

    <!-- 装饰元素 -->
    <div class="magic-circle circle-1"></div>
    <div class="magic-circle circle-2"></div>
  </main>
</template>

<style scoped>
.landing-screen {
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

.landing-content {
  position: relative;
  z-index: 10;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  max-width: 500px;
  width: 100%;
}

.brand-section {
  margin-bottom: 48px;
}

.logo-circle {
  width: 120px;
  height: 120px;
  border-radius: 50%;
  background: var(--tarot-gradient);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 32px;
  box-shadow: 0 20px 40px rgba(119, 90, 25, 0.2);
  animation: float-logo 6s ease-in-out infinite;
}

.logo-icon {
  color: white;
}

@keyframes float-logo {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.brand-name {
  font-family: var(--font-headline);
  font-size: clamp(32px, 8vw, 48px);
  font-weight: 700;
  color: var(--color-on-surface);
  margin-bottom: 8px;
  letter-spacing: 0.02em;
}

.brand-tagline {
  font-family: var(--font-label);
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.3em;
  text-transform: uppercase;
  color: var(--color-primary);
  opacity: 0.8;
}

.welcome-text {
  margin-bottom: 48px;
}

.welcome-text p {
  font-family: var(--font-body);
  font-size: 18px;
  color: var(--color-on-surface-variant);
  line-height: 1.6;
  margin-bottom: 8px;
}

.welcome-text .subtitle {
  font-size: 14px;
  font-style: italic;
  opacity: 0.7;
}

.start-button {
  padding: 16px 64px;
  border-radius: 28px;
  border: none;
  color: white;
  font-family: var(--font-label);
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  cursor: pointer;
  box-shadow: 0 12px 24px rgba(119, 90, 25, 0.3);
  transition: all 0.3s;
}

.start-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 16px 32px rgba(119, 90, 25, 0.4);
}

.start-button:active {
  transform: scale(0.98);
}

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

@media (max-width: 768px) {
  .landing-screen {
    padding: 20px;
  }

  .logo-circle {
    width: 100px;
    height: 100px;
    margin-bottom: 24px;
  }

  .logo-icon {
    width: 40px;
    height: 40px;
  }

  .brand-name {
    font-size: 32px;
  }

  .welcome-text p {
    font-size: 16px;
  }

  .start-button {
    padding: 14px 48px;
    font-size: 13px;
  }

  .circle-1, .circle-2 {
    width: 250px;
    height: 250px;
  }
}
</style>
