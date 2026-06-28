<template>
  <div
    class="dropzone-container"
    :class="{ 'is-dragging': isDragging, 'is-uploading': isUploading }"
    @dragover.prevent="onDragOver"
    @dragleave.prevent="onDragLeave"
    @drop.prevent="onDrop"
    @click="triggerFileInput"
  >
    <input
      type="file"
      ref="fileInput"
      style="display: none"
      accept=".csv, .xlsx, .xls"
      @change="onFileSelected"
    />

    <div class="dropzone-content">
      <div class="icon-wrapper">
        <span v-if="!isUploading" class="upload-icon">📂</span>
        <span v-else class="spinner">⏳</span>
      </div>

      <div v-if="!isUploading" class="text-group">
        <h3>{{ $t('upload.dropzone') }}</h3>
        <p class="subtext">Supports CSV, Excel (.xlsx, .xls) up to 500MB</p>
      </div>

      <div v-else class="text-group">
        <h3>Processing Dataset...</h3>
        <p class="subtext">Scanning columns and profiling schema with Polars</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const emit = defineEmits(['file-dropped']);

const isDragging = ref(false);
const isUploading = ref(false);
const fileInput = ref(null);

function triggerFileInput() {
  if (!isUploading.value) {
    fileInput.value?.click();
  }
}

function onDragOver() {
  isDragging.value = true;
}

function onDragLeave() {
  isDragging.value = false;
}

function onDrop(e) {
  isDragging.value = false;
  const files = e.dataTransfer.files;
  if (files && files.length > 0) {
    emitFile(files[0]);
  }
}

function onFileSelected(e) {
  const files = e.target.files;
  if (files && files.length > 0) {
    emitFile(files[0]);
  }
}

function emitFile(file) {
  const ext = file.name.split('.').pop().toLowerCase();
  if (!['csv', 'xlsx', 'xls'].includes(ext)) {
    alert('Invalid file format. Please upload a CSV or Excel file.');
    return;
  }
  emit('file-dropped', file);
}

function setUploading(state) {
  isUploading.value = state;
}

defineExpose({ setUploading });
</script>

<style scoped>
.dropzone-container {
  border: 2px dashed var(--color-border);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  background-color: var(--color-surface);
  text-align: center;
  cursor: pointer;
  transition: all var(--transition-normal);
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 220px;
}

.dropzone-container:hover, .dropzone-container.is-dragging {
  border-color: var(--color-primary);
  background-color: rgba(0, 201, 167, 0.05);
  box-shadow: var(--shadow-glow);
}

.dropzone-container.is-uploading {
  cursor: wait;
  border-style: solid;
  border-color: var(--color-accent);
}

.dropzone-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-3);
}

.icon-wrapper {
  font-size: 40px;
}

.spinner {
  display: inline-block;
  animation: pulse 1.5s infinite;
}

@keyframes pulse {
  0% { transform: scale(1); opacity: 0.8; }
  50% { transform: scale(1.1); opacity: 1; }
  100% { transform: scale(1); opacity: 0.8; }
}

.text-group h3 {
  font-size: var(--font-size-lg);
  font-weight: 600;
  color: var(--color-text);
}

.subtext {
  font-size: var(--font-size-sm);
  color: var(--color-text-muted);
}
</style>
