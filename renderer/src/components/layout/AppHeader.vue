<template>
  <header class="app-header">
    <div class="status-indicator">
      <span class="status-dot" :class="{ connected: appStore.isConnected }"></span>
      <span class="status-text">
        {{ appStore.isConnected ? $t('app.status_connected') : $t('app.status_connecting') }}
        <template v-if="appStore.enginePort"> (Port {{ appStore.enginePort }})</template>
      </span>
    </div>

    <div class="actions">
      <button class="lang-btn" @click="toggleLanguage">
        🌐 {{ appStore.locale.toUpperCase() }}
      </button>
    </div>
  </header>
</template>

<script setup>
import { useAppStore } from '../../stores/app.store';
import { useI18n } from 'vue-i18n';

const appStore = useAppStore();
const { locale } = useI18n();

function toggleLanguage() {
  const nextLang = appStore.locale === 'en' ? 'bn' : 'en';
  appStore.setLocale(nextLang);
  locale.value = nextLang;
}
</script>

<style scoped>
.app-header {
  height: 60px;
  background-color: var(--color-surface);
  border-bottom: 1px solid var(--color-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 var(--space-5);
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--font-size-sm);
  color: var(--color-text-muted);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background-color: var(--color-warning);
}

.status-dot.connected {
  background-color: var(--color-success);
  box-shadow: 0 0 8px var(--color-success);
}

.lang-btn {
  background-color: var(--color-surface-2);
  border: 1px solid var(--color-border);
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-sm);
  font-size: var(--font-size-sm);
  font-weight: 600;
  transition: background-color var(--transition-fast);
}

.lang-btn:hover {
  background-color: var(--color-border);
}
</style>
