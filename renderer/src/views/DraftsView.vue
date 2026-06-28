<template>
  <div class="page-container">
    <div class="header-section">
      <h2>Automated Message & Email Drafts</h2>
      <p class="subtitle">Generate personalized customer reminders for policy renewals or payment dates</p>
    </div>

    <div class="card config-card">
      <div class="form-grid">
        <div class="form-group">
          <label>Select Dataset</label>
          <select v-model="selectedUploadId" class="input-field">
            <option disabled value="">Choose an uploaded dataset</option>
            <option v-for="u in uploads" :key="u.id" :value="u.id">
              {{ u.filename }} ({{ u.row_count.toLocaleString() }} rows)
            </option>
          </select>
        </div>

        <div class="form-group">
          <label>Message Type</label>
          <select v-model="messageType" class="input-field">
            <option value="reminder">Overdue Premium Reminder</option>
            <option value="welcome">Policy Onboarding Welcome</option>
            <option value="alert">Account Anomaly Alert</option>
          </select>
        </div>
      </div>

      <div class="form-group" style="margin-top: var(--space-4);">
        <label>Context / Target Filter Rule</label>
        <input
          v-model="contextRule"
          type="text"
          class="input-field"
          placeholder="e.g. Filter customers with due dates past June 2026"
        />
      </div>

      <div class="action-row">
        <button class="btn-primary" :disabled="!selectedUploadId || isGenerating" @click="generateDrafts">
          {{ isGenerating ? 'Generating Drafts...' : '✨ Generate Draft Messages' }}
        </button>
      </div>
    </div>

    <div class="drafts-results card" style="margin-top: var(--space-5);">
      <h3>Generated Drafts ({{ drafts.length }})</h3>
      
      <div v-if="drafts.length === 0" class="empty-msg">
        No drafts generated yet. Select a dataset and click "Generate Draft Messages".
      </div>

      <div v-else class="draft-cards-list">
        <div v-for="d in drafts" :key="d.id" class="card draft-card">
          <div class="draft-header">
            <span class="recipient-badge">👤 {{ d.recipient }}</span>
            <button class="copy-btn" @click="copyDraft(d)">📋 Copy Text</button>
          </div>
          <div class="draft-subject"><strong>Subject:</strong> {{ d.subject }}</div>
          <div class="draft-body">{{ d.body }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useAppStore } from '../stores/app.store';

const appStore = useAppStore();
const uploads = ref([]);
const drafts = ref([]);
const selectedUploadId = ref('');
const messageType = ref('reminder');
const contextRule = ref('');
const isGenerating = ref(false);

onMounted(async () => {
  await fetchUploads();
  await fetchDrafts();
});

async function fetchUploads() {
  const port = appStore.enginePort || 17432;
  try {
    const res = await fetch(`http://127.0.0.1:${port}/api/uploads`);
    if (res.ok) uploads.value = await res.json();
  } catch (err) {
    console.error(err);
  }
}

async function fetchDrafts() {
  const port = appStore.enginePort || 17432;
  try {
    const res = await fetch(`http://127.0.0.1:${port}/api/drafts`);
    if (res.ok) drafts.value = await res.json();
  } catch (err) {
    console.error(err);
  }
}

async function generateDrafts() {
  if (!selectedUploadId.value) return;
  isGenerating.value = true;
  const port = appStore.enginePort || 17432;

  try {
    const res = await fetch(`http://127.0.0.1:${port}/api/draft`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        upload_id: selectedUploadId.value,
        message_type: messageType.value,
        context: contextRule.value,
        language: appStore.locale
      })
    });

    if (!res.ok) throw new Error('Failed to generate drafts');
    await fetchDrafts();
  } catch (err) {
    alert(`Draft Error: ${err.message}`);
  } finally {
    isGenerating.value = false;
  }
}

function copyDraft(d) {
  navigator.clipboard.writeText(`Subject: ${d.subject}\n\n${d.body}`);
  alert(`Copied draft for ${d.recipient} to clipboard!`);
}
</script>

<style scoped>
.header-section { margin-bottom: var(--space-4); }
.subtitle { color: var(--color-text-muted); font-size: var(--font-size-sm); margin-top: var(--space-1); }

.form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: var(--space-4); }

.form-group label { display: block; font-size: var(--font-size-xs); font-weight: 600; color: var(--color-text-muted); margin-bottom: var(--space-1); text-transform: uppercase; }

.input-field {
  width: 100%;
  padding: var(--space-2) var(--space-3);
  background-color: var(--color-surface-2);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text);
}

.action-row { margin-top: var(--space-4); display: flex; justify-content: flex-end; }

.drafts-results h3 { font-size: var(--font-size-base); font-weight: 600; margin-bottom: var(--space-3); }

.empty-msg { color: var(--color-text-muted); font-size: var(--font-size-sm); text-align: center; padding: var(--space-5); }

.draft-cards-list { display: flex; flex-direction: column; gap: var(--space-3); }

.draft-card { background-color: var(--color-surface-2); padding: var(--space-3) var(--space-4); }

.draft-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: var(--space-2); }

.recipient-badge { font-weight: 600; color: var(--color-primary); font-size: var(--font-size-sm); }

.copy-btn { font-size: var(--font-size-xs); color: var(--color-text-muted); background-color: var(--color-surface); padding: 4px 8px; border-radius: var(--radius-sm); border: 1px solid var(--color-border); }
.copy-btn:hover { color: var(--color-text); background-color: var(--color-border); }

.draft-subject { font-size: var(--font-size-sm); margin-bottom: var(--space-1); }
.draft-body { font-size: var(--font-size-sm); white-space: pre-wrap; color: var(--color-text-muted); line-height: 1.5; }
</style>
