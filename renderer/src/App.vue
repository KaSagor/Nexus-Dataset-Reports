<template>
  <div class="app-layout">
    <AppSidebar />
    <div class="main-content">
      <AppHeader />
      <router-view />
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue';
import AppSidebar from './components/layout/AppSidebar.vue';
import AppHeader from './components/layout/AppHeader.vue';
import { useAppStore } from './stores/app.store';

const appStore = useAppStore();

onMounted(async () => {
  if (window.electronAPI) {
    try {
      const port = await window.electronAPI.getEnginePort();
      appStore.setEnginePort(port);
    } catch (err) {
      console.error('Failed to resolve engine port:', err);
    }
  } else {
    // Web dev fallback
    appStore.setEnginePort(17432);
  }
});
</script>
