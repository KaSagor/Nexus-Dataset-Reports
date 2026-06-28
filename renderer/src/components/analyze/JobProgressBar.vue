<template>
  <div class="job-progress-card card">
    <div class="progress-header">
      <span class="pulse-dot"></span>
      <h3>{{ stageText }}</h3>
      <span class="pct-label">{{ pct }}%</span>
    </div>

    <div class="bar-background">
      <div class="bar-fill" :style="{ width: pct + '%' }"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';

const props = defineProps({
  jobId: {
    type: String,
    required: true
  },
  baseUrl: {
    type: String,
    required: true
  }
});

const emit = defineEmits(['complete', 'failed']);

const pct = ref(0);
const stageText = ref('Initializing analysis...');
let evtSource = null;

onMounted(() => {
  const url = `${props.baseUrl}/api/progress/${props.jobId}`;
  evtSource = new EventSource(url);

  evtSource.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      if (data.pct !== undefined) pct.value = data.pct;
      if (data.stage) stageText.value = data.stage;

      if (data.status === 'done') {
        evtSource.close();
        emit('complete', data.report_id);
      } else if (data.status === 'failed') {
        evtSource.close();
        emit('failed', data.error || 'Analysis failed');
      }
    } catch (err) {
      console.error('SSE parse error:', err);
    }
  };

  evtSource.onerror = (err) => {
    console.error('SSE connection error:', err);
  };
});

onUnmounted(() => {
  if (evtSource) evtSource.close();
});
</script>

<style scoped>
.job-progress-card {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
  margin-top: var(--space-5);
  padding: var(--space-5);
  background-color: var(--color-surface);
  border-color: var(--color-primary);
  box-shadow: var(--shadow-glow);
}

.progress-header {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.pulse-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background-color: var(--color-primary);
  box-shadow: 0 0 10px var(--color-primary);
  animation: blink 1.2s infinite;
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.3; }
}

.progress-header h3 {
  font-size: var(--font-size-base);
  font-weight: 600;
  flex: 1;
}

.pct-label {
  font-size: var(--font-size-lg);
  font-weight: 700;
  color: var(--color-primary);
}

.bar-background {
  height: 8px;
  background-color: var(--color-surface-2);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  background-color: var(--color-primary);
  transition: width 300ms ease;
}
</style>
