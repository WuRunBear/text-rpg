<script setup lang="ts">
import { Home, MessageSquare, Settings } from 'lucide-vue-next';

const props = defineProps<{ active: string }>();
const emit = defineEmits<{ navigate: [screen: 'landing' | 'paths' | 'config'] }>();
</script>

<template>
  <nav class="bottom-nav">
    <div class="bottom-nav-inner">
      <button
        class="nav-item"
        :class="{ active: active === 'landing' }"
        @click="emit('navigate', 'landing')"
      >
        <Home :size="22" />
        <span>首页</span>
      </button>
      <button
        class="nav-item"
        :class="{ active: active === 'paths' }"
        @click="emit('navigate', 'paths')"
      >
        <MessageSquare :size="22" />
        <span>对话</span>
      </button>
      <button
        class="nav-item"
        :class="{ active: active === 'config' }"
        @click="emit('navigate', 'config')"
      >
        <Settings :size="22" />
        <span>设置</span>
      </button>
    </div>
  </nav>
</template>
