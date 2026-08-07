<script setup lang="ts">
import { inject, type Ref } from 'vue';
import {
  Sparkles,
  Search,
  Sun,
  Moon,
  BookOpen,
  Heart,
  Coins,
  Settings,
  ArrowRight
} from 'lucide-vue-next';

const emit = defineEmits<{
  config: [];
  selectRole: [roleId: string];
  divination: [];
}>();

const theme = inject<Ref<'light' | 'dark'>>('theme')!;
const toggleTheme = inject<() => void>('toggleTheme')!;
</script>

<template>
  <div class="welcome-screen parchment-grain">
    <!-- 固定顶部导航 -->
    <header class="welcome-header glass-vessel">
      <div class="header-container">
        <div class="brand">
          <Sparkles :size="24" class="brand-icon" />
          <span class="brand-name">灵境奥秘</span>
        </div>
        <div class="header-actions">
          <button
            class="icon-btn"
            @click="toggleTheme"
            :aria-label="theme === 'dark' ? '切换浅色主题' : '切换深色主题'"
            :title="theme === 'dark' ? '切换浅色主题' : '切换深色主题'"
          >
            <Sun v-if="theme === 'dark'" :size="20" />
            <Moon v-else :size="20" />
          </button>
          <button class="icon-btn" aria-label="搜索" title="搜索">
            <Search :size="20" />
          </button>
          <button class="icon-btn" @click="emit('config')" aria-label="配置AI模型" title="配置AI模型">
            <Settings :size="20" />
          </button>
        </div>
      </div>
      <div class="header-divider"></div>
    </header>

    <main class="welcome-content">
      <!-- Hero区域 -->
      <section class="hero-section">
        <div class="star-decoration">
          <Sparkles :size="96" />
        </div>
        <h1 class="hero-title">选择你的奥秘之路</h1>
        <p class="hero-subtitle">星辰为你的下一次启示排列</p>
      </section>

      <!-- Bento Grid卡片 -->
      <div class="bento-grid">
        <!-- 小卡片容器 -->
        <div class="small-cards-column">
          <!-- 学术追求 -->
          <button class="path-card small-card" @click="emit('selectRole', 'zhangxuefeng')" aria-label="选择张雪峰学业导师">
            <div class="card-image">
              <img :src="'/images/academic.jpg'" alt="学术追求" />
              <div class="image-overlay"></div>
              <div class="icon-badge blue">
                <BookOpen :size="20" />
              </div>
            </div>
            <div class="card-body">
              <div class="card-label-tag blue">学业导师</div>
              <h3 class="card-title-small">张雪峰</h3>
              <p class="card-desc">用就业数据说话，让普通家庭的孩子少走弯路。</p>
            </div>
            <div class="gradient-bar blue"></div>
          </button>

          <!-- 心之回响 -->
          <button class="path-card small-card" @click="emit('selectRole', 'tongjincheng')" aria-label="选择童锦程爱情导师">
            <div class="card-image">
              <img :src="'/images/heart.jpg'" alt="心之回响" />
              <div class="image-overlay"></div>
              <div class="icon-badge pink">
                <Heart :size="20" />
              </div>
            </div>
            <div class="card-body">
              <div class="card-label-tag pink">爱情导师</div>
              <h3 class="card-title-small">童锦程</h3>
              <p class="card-desc">说实话兄弟们，真诚才是最高级的套路。</p>
            </div>
            <div class="gradient-bar pink"></div>
          </button>

          <!-- 财富与权力 -->
          <button class="path-card small-card" @click="emit('selectRole', 'elonmusk')" aria-label="选择Elon Musk财富导师">
            <div class="card-image">
              <img :src="'/images/wealth.jpg'" alt="财富与权力" />
              <div class="image-overlay"></div>
              <div class="icon-badge amber">
                <Coins :size="20" />
              </div>
            </div>
            <div class="card-body">
              <div class="card-label-tag amber">财富导师</div>
              <h3 class="card-title-small">Elon Musk <span class="chinese-name">(埃隆·马斯克)</span></h3>
              <p class="card-desc">先算渐近极限,物理定律是唯一硬约束。</p>
            </div>
            <div class="gradient-bar amber"></div>
          </button>

          <!-- 自定义角色卡片 -->
          <button class="path-card small-card config-card" @click="emit('selectRole', 'custom')" aria-label="创建自定义角色">
            <div class="card-image config-image">
              <img :src="'/images/divination.jpg'" alt="自定义角色" />
              <div class="image-overlay"></div>
              <div class="icon-badge purple">
                <Settings :size="20" />
              </div>
            </div>
            <div class="card-body">
              <span class="card-label purple">自定义</span>
              <h3 class="card-title-small">自定义角色</h3>
              <p class="card-desc">创造你的专属AI对话伙伴，定义独特角色。</p>
            </div>
            <div class="gradient-bar purple"></div>
          </button>
        </div>
      </div>

      <!-- Daily Divination -->
      <section class="daily-divination">
        <div class="divination-image">
          <div class="pulse-ring"></div>
          <img :src="'/images/divination.jpg'" class="circle-image" alt="每日占卜" />
          <div class="floating-card glass-vessel">
            <Sparkles :size="20" class="card-icon" />
            <p class="card-text">灵魂向导激活："星辰"正在守护着你。</p>
          </div>
        </div>
        <div class="divination-text">
          <h3 class="divination-title">每日占卜</h3>
          <p class="divination-description">
            每天，灵境奥秘都会根据你的宇宙排列提供独特的角色扮演提示。
            今日主题：<span class="theme-highlight">太阳逆位</span>——在阴影中重新发现喜悦的旅程。
          </p>
          <div class="divination-link">
            <span class="link-line"></span>
            <a href="javascript:void(0)" class="read-more" @click="emit('divination')">
              阅读完整预言 <ArrowRight :size="16" class="arrow-icon" />
            </a>
          </div>
        </div>
      </section>

      <!-- 引用 -->
      <div class="quote-section">
        <p class="quote-text">"星辰不会强迫我们，它们只是引导我们。"</p>
      </div>
    </main>
  </div>
</template>

<style scoped>
.welcome-screen {
  min-height: 100vh;
  width: 100%;
  position: relative;
}

/* 固定顶部导航 */
.welcome-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 50;
  box-shadow: 0 12px 32px rgba(28, 28, 24, 0.04);
}

.header-container {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  height: 64px;
  max-width: 1400px;
  margin: 0 auto;
}

.brand {
  display: flex;
  align-items: center;
  gap: 8px;
}

.brand-icon {
  color: var(--color-primary);
}

.brand-name {
  font-family: var(--font-headline);
  font-size: 20px;
  font-weight: 700;
  letter-spacing: 0.3em;
  text-transform: uppercase;
  color: var(--color-primary);
}

.header-actions {
  display: flex;
  gap: 24px;
  align-items: center;
}

.icon-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: var(--color-on-surface-variant);
  transition: color 0.2s;
  padding: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.icon-btn:hover {
  color: var(--color-primary);
}

.header-divider {
  height: 1px;
  width: 100%;
  background: linear-gradient(to right, transparent, var(--color-outline-variant) 30%, var(--color-outline-variant) 70%, transparent);
}

/* 主内容区 */
.welcome-content {
  padding: 96px 24px 64px;
  max-width: 1400px;
  margin: 0 auto;
}

/* Hero区域 */
.hero-section {
  text-align: center;
  margin-bottom: 64px;
  position: relative;
}

.star-decoration {
  position: absolute;
  top: -48px;
  left: 50%;
  transform: translateX(-50%);
  color: var(--color-primary-container);
  opacity: 0.2;
  pointer-events: none;
}

.hero-title {
  font-family: var(--font-headline);
  font-size: clamp(32px, 6vw, 48px);
  font-weight: 400;
  color: var(--color-on-surface);
  margin-bottom: 16px;
  letter-spacing: -0.02em;
}

.hero-subtitle {
  font-family: var(--font-label);
  font-size: 12px;
  font-weight: 400;
  letter-spacing: 0.2em;
  text-transform: uppercase;
  color: var(--color-outline);
  font-style: italic;
}

/* Bento Grid */
.bento-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 32px;
  margin-bottom: 96px;
}

@media (min-width: 768px) {
  .bento-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 48px;
  }
}

/* 小卡片列 */
.small-cards-column {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.small-card {
  background: var(--color-surface-container-low);
  border: 1px solid var(--color-outline-variant);
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  display: block;
  width: 100%;
  padding: 0;
  text-align: left;
  font: inherit;
  transition: all 0.5s;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.small-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.1);
}

.card-image {
  height: 128px;
  width: 100%;
  position: relative;
  overflow: hidden;
}

.card-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  opacity: 0.6;
}

.image-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, var(--color-surface-container-low), transparent);
}

.config-image {
  position: relative;
  background: linear-gradient(135deg, var(--color-primary) 0%, var(--color-primary-container) 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.config-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  opacity: 0.4;
  position: absolute;
  inset: 0;
}

.icon-badge {
  position: absolute;
  top: 16px;
  left: 16px;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
}

.icon-badge.blue {
  background: rgba(2, 132, 199, 0.2);
  color: #0284c7;
}

[data-theme="dark"] .icon-badge.blue {
  background: rgba(2, 132, 199, 0.3);
  color: #38bdf8;
}

.icon-badge.pink {
  background: rgba(219, 39, 119, 0.2);
  color: #db2777;
}

[data-theme="dark"] .icon-badge.pink {
  background: rgba(219, 39, 119, 0.3);
  color: #f472b6;
}

.icon-badge.amber {
  background: rgba(217, 119, 6, 0.2);
  color: #d97706;
}

[data-theme="dark"] .icon-badge.amber {
  background: rgba(234, 88, 12, 0.3);
  color: #fb923c;
}

.icon-badge.purple {
  background: rgba(147, 51, 234, 0.2);
  color: #9333ea;
}

[data-theme="dark"] .icon-badge.purple {
  background: rgba(147, 51, 234, 0.3);
  color: #a78bfa;
}

.card-body {
  padding: 24px;
  padding-top: 8px;
}

.card-label {
  font-family: var(--font-label);
  font-size: 9px;
  font-weight: 600;
  letter-spacing: 0.2em;
  text-transform: uppercase;
}

.card-label.blue { color: #0284c7; }
.card-label.pink { color: #db2777; }
.card-label.amber { color: #d97706; }
.card-label.purple { color: #9333ea; }

[data-theme="dark"] .card-label.blue { color: #38bdf8; }
[data-theme="dark"] .card-label.pink { color: #f472b6; }
[data-theme="dark"] .card-label.amber { color: #fb923c; }
[data-theme="dark"] .card-label.purple { color: #a78bfa; }

/* 醒目标签样式 */
.card-label-tag {
  display: inline-block;
  padding: 6px 16px;
  border-radius: 50px;
  font-family: var(--font-label);
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0.1em;
  margin-bottom: 8px;
}

.card-label-tag.blue {
  background: rgba(2, 132, 199, 0.12);
  color: #0284c7;
}

.card-label-tag.pink {
  background: rgba(219, 39, 119, 0.12);
  color: #db2777;
}

.card-label-tag.amber {
  background: rgba(217, 119, 6, 0.12);
  color: #d97706;
}

[data-theme="dark"] .card-label-tag.blue {
  background: rgba(56, 189, 248, 0.15);
  color: #38bdf8;
}

[data-theme="dark"] .card-label-tag.pink {
  background: rgba(244, 114, 182, 0.15);
  color: #f472b6;
}

[data-theme="dark"] .card-label-tag.amber {
  background: rgba(251, 146, 60, 0.15);
  color: #fb923c;
}

.card-title-small {
  font-family: var(--font-headline);
  font-size: 22px;
  font-weight: 700;
  color: var(--color-on-surface);
  margin: 8px 0;
  letter-spacing: -0.01em;
}

.chinese-name {
  font-size: 15px;
  color: var(--color-on-surface-variant);
  font-weight: 400;
}

.card-desc {
  font-family: var(--font-body);
  font-size: 12px;
  line-height: 1.6;
  color: var(--color-on-surface-variant);
}

.gradient-bar {
  height: 4px;
  width: 100%;
}

.gradient-bar.blue {
  background: linear-gradient(to right, #0284c7, var(--color-primary-container));
}

.gradient-bar.pink {
  background: linear-gradient(to right, #db2777, var(--color-primary-container));
}

.gradient-bar.amber {
  background: linear-gradient(to right, #d97706, var(--color-primary-container));
}

.gradient-bar.purple {
  background: linear-gradient(to right, #9333ea, var(--color-primary-container));
}

/* Daily Divination */
.daily-divination {
  display: grid;
  grid-template-columns: 1fr;
  gap: 48px;
  align-items: center;
  margin-bottom: 80px;
}

@media (min-width: 768px) {
  .daily-divination {
    grid-template-columns: 1fr 1fr;
  }
}

.divination-image {
  position: relative;
  display: flex;
  justify-content: center;
  align-items: center;
}

.pulse-ring {
  position: absolute;
  width: 100%;
  height: 100%;
  max-width: 400px;
  max-height: 400px;
  border-radius: 50%;
  border: 1px solid var(--color-primary-container);
  opacity: 0.2;
  animation: pulse 8s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); opacity: 0.2; }
  50% { transform: scale(1.05); opacity: 0.3; }
}

.circle-image {
  width: 100%;
  max-width: 350px;
  aspect-ratio: 1;
  border-radius: 50%;
  object-fit: cover;
  border: 4px solid var(--color-surface);
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15);
  position: relative;
  z-index: 10;
}

.floating-card {
  position: absolute;
  bottom: -24px;
  right: -24px;
  z-index: 20;
  padding: 16px;
  border: 1px solid var(--color-outline-variant);
  border-radius: 12px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
  max-width: 200px;
  animation: float-card 6s ease-in-out infinite;
}

@keyframes float-card {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.card-icon {
  color: var(--color-primary);
  margin-bottom: 8px;
}

.card-text {
  font-family: var(--font-label);
  font-size: 10px;
  line-height: 1.4;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.divination-title {
  font-family: var(--font-headline);
  font-size: 28px;
  font-weight: 400;
  color: var(--color-on-surface);
  margin-bottom: 24px;
}

.divination-description {
  font-family: var(--font-body);
  font-size: 16px;
  line-height: 1.6;
  color: var(--color-on-surface-variant);
  margin-bottom: 32px;
}

.theme-highlight {
  color: var(--color-primary);
  font-style: italic;
}

.divination-link {
  display: flex;
  align-items: center;
  gap: 16px;
}

.link-line {
  width: 48px;
  height: 1px;
  background: var(--color-outline-variant);
}

.read-more {
  font-family: var(--font-label);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  color: var(--color-primary);
  text-decoration: none;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.3s;
}

.read-more:hover {
  color: var(--color-primary-container);
  gap: 12px;
}

.arrow-icon {
  transition: transform 0.3s;
}

.read-more:hover .arrow-icon {
  transform: translateX(4px);
}

/* 引用 */
.quote-section {
  padding: 48px 0;
  border-top: 1px solid var(--color-outline-variant);
  opacity: 0.4;
  text-align: center;
}

.quote-text {
  font-family: var(--font-headline);
  font-size: 20px;
  font-style: italic;
  color: var(--color-on-surface-variant);
  line-height: 1.6;
  max-width: 600px;
  margin: 0 auto;
}

/* 移动端优化 */
@media (max-width: 768px) {
  .welcome-content {
    padding: 80px 16px 48px;
  }

  .hero-section {
    margin-bottom: 48px;
  }

  .star-decoration {
    display: none;
  }

  .bento-grid {
    gap: 24px;
    margin-bottom: 64px;
  }

  .daily-divination {
    gap: 32px;
    margin-bottom: 48px;
  }

  .floating-card {
    bottom: -16px;
    right: -16px;
    max-width: 160px;
    padding: 12px;
  }

  .divination-title {
    font-size: 24px;
  }

  .divination-description {
    font-size: 14px;
  }

  .quote-text {
    font-size: 16px;
  }
}
</style>
