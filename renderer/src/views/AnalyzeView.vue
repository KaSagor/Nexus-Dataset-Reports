<template>
  <div class="page-container">
    <div class="header-section">
      <h2>Configure AI Dataset Analysis</h2>
      <p class="subtitle" v-if="uploadStore.activeUpload">
        Analyzing dataset: <strong>{{ uploadStore.activeUpload.filename }}</strong> 
        ({{ uploadStore.activeUpload.row_count.toLocaleString() }} rows)
      </p>
    </div>

    <div v-if="!activeJobId" class="config-flow">
      <div class="section-block">
        <h3>1. Select Report Focus</h3>
        <ReportTypeSelector
          :selected-id="selectedReportType"
          @select="selectedReportType = $event"
        />
      </div>

      <div class="section-block card" style="margin-top: var(--space-5);">
        <h3>2. Custom Focus Prompt (Optional)</h3>
        <textarea
          v-model="userPrompt"
          class="prompt-textarea"
          placeholder="e.g. Focus on identify agents with sales under 50,000 BDT or highlight anomaly transactions in DPS policies."
        ></textarea>
      </div>

      <div class="action-bar">
        <button class="btn-primary btn-large" @click="startAnalysis">
          ⚡ Run AI Analysis Job
        </button>
      </div>
    </div>

    <div v-else class="progress-flow">
      <JobProgressBar
        :job-id="activeJobId"
        :base-url="apiBaseUrl"
        @complete="onJobComplete"
        @failed="onJobFailed"
      />
    </div>

    <div v-if="errorMsg" class="error-banner">
      ⚠️ {{ errorMsg }}
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useUploadStore } from '../stores/upload.store';
import { useAppStore } from '../stores/app.store';
import ReportTypeSelector from '../components/analyze/ReportTypeSelector.vue';
import JobProgressBar from '../components/analyze/JobProgressBar.vue';

const route = useRoute();
const router = useRouter();
const uploadStore = useUploadStore();
const appStore = useAppStore();

const selectedReportType = ref('sales');
const userPrompt = ref('');
const activeJobId = ref(null);
const errorMsg = ref(null);

const apiBaseUrl = computed(() => {
  const port = appStore.enginePort || 17432;
  return `http://127.0.0.1:${port}`;
});

onMounted(() => {
  if (!uploadStore.activeUpload) {
    // If navigated directly, redirect back to upload or dashboard
    const uploadId = route.params.id;
    if (uploadId) {
      uploadStore.setActiveUpload({ upload_id: uploadId, filename: 'Selected Dataset', row_count: 0 });
    } else {
      router.push('/upload');
    }
  }
});

async function startAnalysis() {
  errorMsg.value = null;
  const uploadId = uploadStore.activeUpload?.upload_id || route.params.id;

  try {
    const res = await fetch(`${apiBaseUrl.value}/api/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        upload_id: uploadId,
        file_path: uploadStore.activeUpload?.file_path || '',
        report_type: selectedReportType.value,
        user_prompt: userPrompt.value,
        language: appStore.locale
      })
    });

    if (!res.ok) throw new Error('Failed to dispatch analysis job');

    const data = await res.json();
    activeJobId.value = data.job_id;
  } catch (err) {
    console.error('Dispatch error:', err);
    errorMsg.value = err.message;
  }
}

function onJobComplete(reportId) {
  router.push(`/report/${reportId}`);
}

function onJobFailed(err) {
  errorMsg.value = err;
  activeJobId.value = null;
}
</script>

<style scoped>
.header-section { margin-bottom: var(--space-4); }
.subtitle { color: var(--color-text-muted); font-size: var(--font-size-sm); margin-top: var(--space-1); }
.section-block h3 { font-size: var(--font-size-base); font-weight: 600; margin-bottom: var(--space-2); }

.prompt-textarea {
  width: 100%;
  height: 90px;
  background-color: var(--color-surface-2);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  padding: var(--space-3);
  color: var(--color-text);
  margin-top: var(--space-2);
  resize: vertical;
}

.prompt-textarea:focus {
  outline: none;
  border-color: var(--color-primary);
}

.action-bar {
  margin-top: var(--space-5);
  display: flex;
  justify-content: flex-end;
}

.btn-large {
  padding: var(--space-3) var(--space-6);
  font-size: var(--font-size-base);
}

.error-banner {
  margin-top: var(--space-4);
  padding: var(--space-3) var(--space-4);
  background-color: rgba(239, 68, 68, 0.15);
  border: 1px solid var(--color-danger);
  border-radius: var(--radius-sm);
  color: var(--color-danger);
}
</style>
