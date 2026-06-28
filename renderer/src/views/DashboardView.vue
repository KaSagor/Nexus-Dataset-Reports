<template>
  <div class="page-container">
    <div class="header-section">
      <h2>{{ $t('nav.dashboard') }}</h2>
      <p class="subtitle">Overview of datasets, reports, and system activity</p>
    </div>

    <div class="kpi-grid">
      <div class="card kpi-card">
        <span class="kpi-icon">📁</span>
        <div>
          <div class="kpi-value">{{ uploads.length }}</div>
          <div class="kpi-label">Datasets Uploaded</div>
        </div>
      </div>

      <div class="card kpi-card">
        <span class="kpi-icon">📊</span>
        <div>
          <div class="kpi-value">0</div>
          <div class="kpi-label">Reports Generated</div>
        </div>
      </div>

      <div class="card kpi-card">
        <span class="kpi-icon">✉️</span>
        <div>
          <div class="kpi-value">0</div>
          <div class="kpi-label">Email Drafts Created</div>
        </div>
      </div>
    </div>

    <div class="card recent-section">
      <div class="section-header">
        <h3>Recent Uploads</h3>
        <router-link to="/upload" class="btn-primary">+ New Upload</router-link>
      </div>

      <div v-if="uploads.length === 0" class="empty-state">
        No datasets uploaded yet. Click "+ New Upload" to get started.
      </div>

      <table v-else class="uploads-table">
        <thead>
          <tr>
            <th>Filename</th>
            <th>Rows</th>
            <th>Columns</th>
            <th>Uploaded At</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in uploads" :key="item.id">
            <td class="filename-cell">📄 {{ item.filename }}</td>
            <td>{{ item.row_count.toLocaleString() }}</td>
            <td>{{ item.col_count }}</td>
            <td>{{ formatDate(item.uploaded_at) }}</td>
            <td>
              <button class="btn-action" @click="analyzeDataset(item)">
                Analyze →
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useAppStore } from '../stores/app.store';
import { useUploadStore } from '../stores/upload.store';

const router = useRouter();
const appStore = useAppStore();
const uploadStore = useUploadStore();
const uploads = ref([]);

onMounted(async () => {
  await fetchUploads();
});

async function fetchUploads() {
  const port = appStore.enginePort || 17432;
  try {
    const res = await fetch(`http://127.0.0.1:${port}/api/uploads`);
    if (res.ok) {
      uploads.value = await res.json();
    }
  } catch (err) {
    console.error('Failed to fetch uploads:', err);
  }
}

function analyzeDataset(item) {
  uploadStore.setActiveUpload({
    upload_id: item.id,
    filename: item.filename,
    file_path: item.file_path,
    row_count: item.row_count,
    col_count: item.col_count,
    columns: item.col_meta
  });
  router.push(`/analyze/${item.id}`);
}

function formatDate(dateStr) {
  if (!dateStr) return '';
  return new Date(dateStr).toLocaleString();
}
</script>

<style scoped>
.header-section {
  margin-bottom: var(--space-5);
}

.subtitle {
  color: var(--color-text-muted);
  font-size: var(--font-size-sm);
  margin-top: var(--space-1);
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--space-4);
  margin-bottom: var(--space-5);
}

.kpi-card {
  display: flex;
  align-items: center;
  gap: var(--space-4);
}

.kpi-icon {
  font-size: 32px;
}

.kpi-value {
  font-size: var(--font-size-2xl);
  font-weight: 700;
  color: var(--color-primary);
}

.kpi-label {
  font-size: var(--font-size-xs);
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.recent-section {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.empty-state {
  padding: var(--space-6);
  text-align: center;
  color: var(--color-text-muted);
  font-size: var(--font-size-sm);
}

.uploads-table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
  font-size: var(--font-size-sm);
}

.uploads-table th, .uploads-table td {
  padding: var(--space-3) var(--space-4);
  border-bottom: 1px solid var(--color-border);
}

.uploads-table th {
  background-color: var(--color-surface-2);
  color: var(--color-text-muted);
  font-weight: 600;
}

.filename-cell {
  font-weight: 600;
  color: var(--color-text);
}

.btn-action {
  color: var(--color-primary);
  font-weight: 600;
  padding: var(--space-1) var(--space-2);
  border-radius: var(--radius-sm);
  transition: background-color var(--transition-fast);
}

.btn-action:hover {
  background-color: rgba(0, 201, 167, 0.1);
}
</style>
