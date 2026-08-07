<script setup lang="ts">
import { CheckCircle, XCircle } from 'lucide-vue-next';

defineProps<{ message: string; type: 'success' | 'error' }>();
</script>

<template>
  <div class="toast-container" :class="type === 'success' ? 'toast-success' : 'toast-error'">
    <CheckCircle v-if="type === 'success'" :size="16" />
    <XCircle v-else :size="16" />
    <span>{{ message }}</span>
  </div>
</template>
