<template>
  <div class="page-container">
    <div class="header-section">
      <h2>{{ $t('nav.upload') }}</h2>
      <p class="subtitle">Upload insurance or financial datasets (.xlsx, .csv) for processing</p>
    </div>

    <DropZone ref="dropZoneRef" @file-dropped="handleFileUpload" />

    <div v-if="errorMessage" class="error-banner">
      ⚠️ {{ errorMessage }}
    </div>

    <ColumnPreview
      v-if="uploadStore.activeUpload"
      :upload-data="uploadStore.activeUpload"
      @start-analysis="goToAnalyze"
    />
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import DropZone from '../components/upload/DropZone.vue';
import ColumnPreview from '../components/upload/ColumnPreview.vue';
import { useUploadStore } from '../stores/upload.store';
import { useAppStore } from '../stores/app.store';

const router = useRouter();
const uploadStore = useUploadStore();
const appStore = useAppStore();

const dropZoneRef = ref(null);
const errorMessage = ref(null);

async function handleFileUpload(file) {
  errorMessage.value = null;
  dropZoneRef.value?.setUploading(true);

  const formData = new FormData();
  formData.append('file', file);

  const port = appStore.enginePort || 17432;
  const apiUrl = `http://127.0.0.1:${port}/api/upload`;

  try {
    const response = await fetch(apiUrl, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || 'Failed to upload file');
    }

    const data = await response.json();
    uploadStore.setActiveUpload(data);
  } catch (err) {
    console.error('Upload error:', err);
    errorMessage.value = err.message;
  } finally {
    dropZoneRef.value?.setUploading(false);
  }
}

function goToAnalyze() {
  if (uploadStore.activeUpload?.upload_id) {
    router.push(`/analyze/${uploadStore.activeUpload.upload_id}`);
  }
}
</script>

<style scoped>
.header-section {
  margin-bottom: var(--space-4);
}

.subtitle {
  color: var(--color-text-muted);
  font-size: var(--font-size-sm);
  margin-top: var(--space-1);
}

.error-banner {
  margin-top: var(--space-4);
  padding: var(--space-3) var(--space-4);
  background-color: rgba(239, 68, 68, 0.15);
  border: 1px solid var(--color-danger);
  border-radius: var(--radius-sm);
  color: var(--color-danger);
  font-size: var(--font-size-sm);
}
</style>
