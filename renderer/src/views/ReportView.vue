<template>
  <div class="page-container">
    <div v-if="loading" class="loading-state card">
      ⌛ Loading Report Data...
    </div>

    <div v-else-if="error" class="error-banner card">
      ⚠️ {{ error }}
    </div>

    <div v-else-if="report" class="report-wrapper">
      <div class="report-actions-bar card">
        <div>
          <h2>{{ getReportTitle(report.report_type) }}</h2>
          <p class="subtitle">Dataset: {{ report.filename }} ({{ report.row_count.toLocaleString() }} rows) • Created: {{ formatDate(report.created_at) }}</p>
        </div>

        <div class="action-buttons">
          <button class="btn-primary" :disabled="isExporting" @click="exportReport('pdf')">
            {{ isExporting ? 'Exporting...' : '📥 Export PDF' }}
          </button>
          <button class="btn-secondary" :disabled="isExporting" @click="exportReport('excel')">
            {{ isExporting ? 'Exporting...' : '📊 Export Excel' }}
          </button>
        </div>
      </div>

      <div v-if="exportMsg" class="success-banner card success-banner-row">
        <span>✅ {{ exportMsg }}</span>
        <div class="banner-btns">
          <button class="btn-secondary btn-sm" @click="openExportedFile">📂 Open File</button>
          <button class="btn-secondary btn-sm" @click="openExportedFolder">📁 Show in Folder</button>
        </div>
      </div>

      <div class="report-content-grid">
        <div class="main-narrative card">
          <div class="narrative-body" v-html="formattedNarrative"></div>
        </div>

        <div class="sidebar-analytics">
          <div class="card anomaly-card">
            <h3>Detected Anomalies ({{ report.anomalies.length }})</h3>
            <div v-if="report.anomalies.length === 0" class="no-data">
              No statistical outliers detected.
            </div>
            <ul v-else class="anomaly-list">
              <li v-for="(anom, idx) in report.anomalies.slice(0, 10)" :key="idx">
                <span class="anom-col">{{ anom.column }}</span>
                <span class="anom-val">Val: {{ anom.value }}</span>
                <span class="anom-z">Z: {{ anom.z_score }}</span>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import { useAppStore } from '../stores/app.store';

const route = useRoute();
const appStore = useAppStore();

const report = ref(null);
const loading = ref(true);
const error = ref(null);
const isExporting = ref(false);
const exportMsg = ref(null);
const exportedFilePath = ref(null);

onMounted(async () => {
  const reportId = route.params.id;
  if (!reportId) {
    error.value = 'No report ID specified.';
    loading.value = false;
    return;
  }

  const port = appStore.enginePort || 17432;
  try {
    const res = await fetch(`http://127.0.0.1:${port}/api/reports/${reportId}`);
    if (!res.ok) throw new Error('Report not found');
    report.value = await res.json();
  } catch (err) {
    console.error('Fetch report error:', err);
    error.value = err.message;
  } finally {
    loading.value = false;
  }
});

const formattedNarrative = computed(() => {
  if (!report.value?.ai_narrative) return '';
  let html = report.value.ai_narrative
    .replace(/^### (.*$)/gim, '<h3>$1</h3>')
    .replace(/^## (.*$)/gim, '<h2>$1</h2>')
    .replace(/^\* (.*$)/gim, '<li>$1</li>')
    .replace(/^- (.*$)/gim, '<li>$1</li>')
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
  return html.replace(/\n/g, '<br/>');
});

function getReportTitle(type) {
  const titles = {
    sales: 'Monthly Policy Sales Report',
    feedback: 'Customer Feedback Analysis',
    renewal: 'Overdue Premium Renewal Report',
    custom: 'Custom Dataset Audit'
  };
  return titles[type] || 'Dataset Analysis Report';
}

function formatDate(d) {
  return d ? new Date(d).toLocaleString() : '';
}

async function exportReport(format) {
  isExporting.value = true;
  exportMsg.value = null;
  const port = appStore.enginePort || 17432;

  try {
    let selectedPath = null;
    const cleanName = (report.value.filename || 'report').replace(/\.[^/.]+$/, "");
    const ext = format === 'excel' ? 'xlsx' : 'pdf';
    const defaultFileName = `NexusReports_${cleanName}_${report.value.id.slice(0, 6)}.${ext}`;

    if (window.electronAPI && window.electronAPI.showSaveDialog) {
      const result = await window.electronAPI.showSaveDialog({
        title: `Save Exported ${format.toUpperCase()}`,
        defaultPath: defaultFileName,
        filters: [
          format === 'excel'
            ? { name: 'Excel Workbook (*.xlsx)', extensions: ['xlsx'] }
            : { name: 'PDF Document (*.pdf)', extensions: ['pdf'] }
        ]
      });

      if (result.canceled || !result.filePath) {
        isExporting.value = false;
        return;
      }
      selectedPath = result.filePath;
    }

    const res = await fetch(`http://127.0.0.1:${port}/api/export`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        report_id: report.value.id,
        format,
        export_path: selectedPath
      })
    });

    if (!res.ok) throw new Error('Export processing failed on backend');
    const data = await res.json();
    exportedFilePath.value = data.file_path;
    exportMsg.value = `Exported successfully! Saved to: ${data.file_path}`;
  } catch (err) {
    console.error('Export error:', err);
    alert(`Export Error: ${err.message}`);
  } finally {
    isExporting.value = false;
  }
}

function openExportedFile() {
  if (exportedFilePath.value && window.electronAPI && window.electronAPI.openFile) {
    window.electronAPI.openFile(exportedFilePath.value);
  }
}

function openExportedFolder() {
  if (exportedFilePath.value && window.electronAPI && window.electronAPI.openFolder) {
    window.electronAPI.openFolder(exportedFilePath.value);
  }
}
</script>

<style scoped>
.report-wrapper { display: flex; flex-direction: column; gap: var(--space-4); }

.report-actions-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.subtitle { font-size: var(--font-size-sm); color: var(--color-text-muted); margin-top: var(--space-1); }

.action-buttons { display: flex; gap: var(--space-3); }

.btn-secondary {
  background-color: var(--color-surface-2);
  border: 1px solid var(--color-border);
  color: var(--color-text);
  font-weight: 600;
  padding: var(--space-2) var(--space-4);
  border-radius: var(--radius-sm);
}

.btn-secondary:hover { background-color: var(--color-border); }

.success-banner {
  background-color: rgba(34, 197, 94, 0.15);
  border: 1px solid var(--color-success);
  color: var(--color-success);
  font-size: var(--font-size-sm);
}

.success-banner-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-4);
}

.banner-btns {
  display: flex;
  gap: var(--space-2);
}

.btn-sm {
  font-size: 12px;
  padding: 4px 10px;
  cursor: pointer;
}

.report-content-grid {
  display: grid;
  grid-template-columns: 2fr 1fr;
  gap: var(--space-4);
}

.narrative-body {
  line-height: 1.8;
  font-size: var(--font-size-base);
}

.narrative-body :deep(h2), .narrative-body :deep(h3) {
  color: var(--color-primary);
  margin-top: var(--space-4);
  margin-bottom: var(--space-2);
}

.anomaly-card h3 { font-size: var(--font-size-base); font-weight: 600; margin-bottom: var(--space-3); }

.no-data { font-size: var(--font-size-sm); color: var(--color-text-muted); }

.anomaly-list { list-style: none; display: flex; flex-direction: column; gap: var(--space-2); }

.anomaly-list li {
  display: flex;
  justify-content: space-between;
  background-color: var(--color-surface-2);
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-sm);
  font-size: var(--font-size-xs);
}

.anom-col { font-weight: 600; color: var(--color-text); }
.anom-z { color: var(--color-warning); font-weight: 600; }

.loading-state, .error-banner { padding: var(--space-6); text-align: center; }
</style>
