<template>
  <div class="page-container">
    <div class="header-section">
      <h2>{{ $t('nav.settings') }}</h2>
      <p class="subtitle">System preferences, security configurations, and API integrations</p>
    </div>

    <div class="settings-grid">
      <!-- 1. Gemini API Key -->
      <div class="card settings-card">
        <div class="card-title-row">
          <span class="card-icon">🔑</span>
          <div>
            <h3>Google Gemini API Key</h3>
            <p class="card-sub">Encrypted in Windows Credential Manager via Python keyring</p>
          </div>
          <span class="badge" :class="apiKeyConfigured ? 'badge-success' : 'badge-warning'">
            {{ apiKeyConfigured ? 'Configured' : 'Not Set' }}
          </span>
        </div>

        <div class="card-body-form">
          <div class="form-group">
            <label>API Key</label>
            <input
              v-model="apiKeyInput"
              type="password"
              class="input-field"
              placeholder="AIzaSy..."
            />
          </div>
          <div class="btn-row">
            <button class="btn-primary" @click="saveApiKey">Save to Keyring</button>
            <button v-if="apiKeyConfigured" class="btn-danger" @click="removeApiKey">Clear Key</button>
          </div>
        </div>
      </div>

      <!-- 2. Startup PIN Lock -->
      <div class="card settings-card">
        <div class="card-title-row">
          <span class="card-icon">🔒</span>
          <div>
            <h3>Startup Security PIN</h3>
            <p class="card-sub">Lock application launch with a bcrypt-hashed security PIN</p>
          </div>
          <span class="badge" :class="pinEnabled ? 'badge-success' : 'badge-muted'">
            {{ pinEnabled ? 'Enabled' : 'Disabled' }}
          </span>
        </div>

        <div class="card-body-form">
          <div v-if="!pinEnabled" class="form-group">
            <label>New Security PIN (4-6 digits)</label>
            <input
              v-model="newPin"
              type="password"
              maxlength="6"
              class="input-field"
              placeholder="••••"
            />
            <button class="btn-primary" style="margin-top: var(--space-3);" @click="enablePin">
              Enable Security PIN
            </button>
          </div>
          <div v-else>
            <p class="info-text">Startup PIN protection is currently active.</p>
            <button class="btn-danger" style="margin-top: var(--space-3);" @click="disablePin">
              Disable PIN Lock
            </button>
          </div>
        </div>
      </div>

      <!-- 3. System Preferences -->
      <div class="card settings-card">
        <div class="card-title-row">
          <span class="card-icon">🌐</span>
          <div>
            <h3>Regional & Language</h3>
            <p class="card-sub">Application interface language and report translation defaults</p>
          </div>
        </div>

        <div class="card-body-form">
          <div class="form-group">
            <label>Interface Language</label>
            <select v-model="appStore.locale" class="input-field" @change="onLanguageChange">
              <option value="en">English (US)</option>
              <option value="bn">Bengali (বাংলা)</option>
            </select>
          </div>
        </div>
      </div>
    </div>

    <div v-if="feedbackMsg" class="feedback-toast card">
      ℹ️ {{ feedbackMsg }}
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useAppStore } from '../stores/app.store';
import { useI18n } from 'vue-i18n';

const appStore = useAppStore();
const { locale } = useI18n();

const apiKeyConfigured = ref(false);
const apiKeyInput = ref('');
const pinEnabled = ref(false);
const newPin = ref('');
const feedbackMsg = ref(null);

onMounted(async () => {
  await checkApiKeyStatus();
  await checkPinStatus();
});

function showFeedback(msg) {
  feedbackMsg.value = msg;
  setTimeout(() => { feedbackMsg.value = null; }, 4000);
}

async function checkApiKeyStatus() {
  const port = appStore.enginePort || 17432;
  try {
    const res = await fetch(`http://127.0.0.1:${port}/api/settings/api-key/status`);
    if (res.ok) {
      const data = await res.json();
      apiKeyConfigured.value = data.configured;
    }
  } catch (err) { console.error(err); }
}

async function saveApiKey() {
  if (!apiKeyInput.value) return;
  const port = appStore.enginePort || 17432;
  try {
    const res = await fetch(`http://127.0.0.1:${port}/api/settings/api-key`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ api_key: apiKeyInput.value })
    });
    if (!res.ok) throw new Error('Failed to save API key');
    apiKeyInput.value = '';
    await checkApiKeyStatus();
    showFeedback('API key stored securely in Windows Credential Manager.');
  } catch (err) { alert(err.message); }
}

async function removeApiKey() {
  const port = appStore.enginePort || 17432;
  try {
    await fetch(`http://127.0.0.1:${port}/api/settings/api-key`, { method: 'DELETE' });
    await checkApiKeyStatus();
    showFeedback('API key removed.');
  } catch (err) { alert(err.message); }
}

async function checkPinStatus() {
  const port = appStore.enginePort || 17432;
  try {
    const res = await fetch(`http://127.0.0.1:${port}/api/auth/status`);
    if (res.ok) {
      const data = await res.json();
      pinEnabled.value = data.pin_enabled;
    }
  } catch (err) { console.error(err); }
}

async function enablePin() {
  if (!newPin.value || newPin.value.length < 4) {
    alert('PIN must be at least 4 digits');
    return;
  }
  const port = appStore.enginePort || 17432;
  try {
    const res = await fetch(`http://127.0.0.1:${port}/api/auth/set-pin`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ pin: newPin.value })
    });
    if (!res.ok) throw new Error('Failed to set PIN');
    newPin.value = '';
    await checkPinStatus();
    showFeedback('Security PIN enabled with bcrypt encryption.');
  } catch (err) { alert(err.message); }
}

async function disablePin() {
  const port = appStore.enginePort || 17432;
  try {
    await fetch(`http://127.0.0.1:${port}/api/auth/disable-pin`, { method: 'POST' });
    await checkPinStatus();
    showFeedback('Security PIN disabled.');
  } catch (err) { alert(err.message); }
}

function onLanguageChange() {
  locale.value = appStore.locale;
  showFeedback(`Language set to ${appStore.locale === 'en' ? 'English' : 'Bengali'}`);
}
</script>

<style scoped>
.header-section { margin-bottom: var(--space-5); }
.subtitle { color: var(--color-text-muted); font-size: var(--font-size-sm); margin-top: var(--space-1); }

.settings-grid { display: flex; flex-direction: column; gap: var(--space-4); }

.card-title-row { display: flex; align-items: center; gap: var(--space-3); border-bottom: 1px solid var(--color-border); padding-bottom: var(--space-3); margin-bottom: var(--space-4); }
.card-icon { font-size: 24px; }
.card-title-row h3 { font-size: var(--font-size-base); font-weight: 600; }
.card-sub { font-size: var(--font-size-xs); color: var(--color-text-muted); }
.badge { margin-left: auto; font-size: var(--font-size-xs); padding: 2px 8px; border-radius: var(--radius-sm); font-weight: 600; }
.badge-success { background-color: rgba(34, 197, 94, 0.15); color: var(--color-success); }
.badge-warning { background-color: rgba(245, 158, 11, 0.15); color: var(--color-warning); }
.badge-muted { background-color: var(--color-surface-2); color: var(--color-text-muted); }

.form-group { display: flex; flex-direction: column; gap: var(--space-1); max-width: 480px; }
.form-group label { font-size: var(--font-size-xs); font-weight: 600; color: var(--color-text-muted); text-transform: uppercase; }
.input-field { width: 100%; padding: var(--space-2) var(--space-3); background-color: var(--color-surface-2); border: 1px solid var(--color-border); border-radius: var(--radius-sm); color: var(--color-text); }

.btn-row { display: flex; gap: var(--space-3); margin-top: var(--space-3); }
.btn-danger { background-color: rgba(239, 68, 68, 0.15); border: 1px solid var(--color-danger); color: var(--color-danger); font-weight: 600; padding: var(--space-2) var(--space-4); border-radius: var(--radius-sm); }
.btn-danger:hover { background-color: var(--color-danger); color: white; }

.info-text { font-size: var(--font-size-sm); color: var(--color-text-muted); }
.feedback-toast { position: fixed; bottom: var(--space-5); right: var(--space-5); background-color: var(--color-surface-2); border-color: var(--color-primary); color: var(--color-primary); font-size: var(--font-size-sm); z-index: 100; }
</style>
