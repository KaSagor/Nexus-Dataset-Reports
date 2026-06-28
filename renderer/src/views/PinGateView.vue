<template>
  <div class="pin-gate-container">
    <div class="pin-card card">
      <div class="lock-icon">🔒</div>
      <h2>Nexus Dataset Reports Gate</h2>
      <p class="subtitle">Enter your security PIN to unlock application</p>

      <form @submit.prevent="verifyPin" class="pin-form">
        <input
          v-model="pinInput"
          type="password"
          class="pin-field"
          maxlength="6"
          placeholder="••••"
          autofocus
        />
        <button type="submit" class="btn-primary btn-block" :disabled="isVerifying">
          {{ isVerifying ? 'Verifying...' : 'Unlock Application →' }}
        </button>
      </form>

      <div v-if="error" class="error-msg">
        ⚠️ {{ error }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { useAppStore } from '../stores/app.store';

const router = useRouter();
const appStore = useAppStore();

const pinInput = ref('');
const isVerifying = ref(false);
const error = ref(null);

async function verifyPin() {
  if (!pinInput.value) return;
  isVerifying.value = true;
  error.value = null;

  const port = appStore.enginePort || 17432;
  try {
    const res = await fetch(`http://127.0.0.1:${port}/api/auth/verify-pin`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ pin: pinInput.value })
    });

    if (!res.ok) {
      const data = await res.json();
      throw new Error(data.detail || 'Incorrect PIN');
    }

    sessionStorage.setItem('pin_unlocked', 'true');
    router.push('/');
  } catch (err) {
    error.value = err.message;
  } finally {
    isVerifying.value = false;
  }
}
</script>

<style scoped>
.pin-gate-container {
  height: 100vh;
  width: 100vw;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: var(--color-bg);
}

.pin-card {
  width: 380px;
  text-align: center;
  padding: var(--space-6);
}

.lock-icon {
  font-size: 48px;
  margin-bottom: var(--space-2);
}

.subtitle {
  font-size: var(--font-size-sm);
  color: var(--color-text-muted);
  margin-top: var(--space-1);
  margin-bottom: var(--space-5);
}

.pin-form {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.pin-field {
  width: 100%;
  text-align: center;
  font-size: 24px;
  letter-spacing: 6px;
  padding: var(--space-3);
  background-color: var(--color-surface-2);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text);
}

.btn-block {
  width: 100%;
  padding: var(--space-3);
  font-size: var(--font-size-base);
}

.error-msg {
  margin-top: var(--space-4);
  color: var(--color-danger);
  font-size: var(--font-size-sm);
}
</style>
