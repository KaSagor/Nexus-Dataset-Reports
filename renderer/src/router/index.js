import { createRouter, createWebHashHistory } from 'vue-router';
import DashboardView from '../views/DashboardView.vue';
import UploadView from '../views/UploadView.vue';
import AnalyzeView from '../views/AnalyzeView.vue';
import ReportView from '../views/ReportView.vue';
import DraftsView from '../views/DraftsView.vue';
import SettingsView from '../views/SettingsView.vue';
import PinGateView from '../views/PinGateView.vue';

const routes = [
  { path: '/pingate', name: 'pingate', component: PinGateView },
  { path: '/', name: 'dashboard', component: DashboardView },
  { path: '/upload', name: 'upload', component: UploadView },
  { path: '/analyze/:id', name: 'analyze', component: AnalyzeView },
  { path: '/report/:id', name: 'report', component: ReportView },
  { path: '/drafts', name: 'drafts', component: DraftsView },
  { path: '/settings', name: 'settings', component: SettingsView }
];

const router = createRouter({
  history: createWebHashHistory(),
  routes
});

router.beforeEach(async (to, from, next) => {
  if (to.name === 'pingate') return next();

  const isUnlocked = sessionStorage.getItem('pin_unlocked') === 'true';
  if (isUnlocked) return next();

  // Check if PIN lock is enabled on backend
  try {
    const port = window.electronAPI ? await window.electronAPI.getEnginePort() : 17432;
    const res = await fetch(`http://127.0.0.1:${port}/api/auth/status`);
    if (res.ok) {
      const data = await res.json();
      if (data.pin_enabled) {
        return next({ name: 'pingate' });
      }
    }
  } catch (err) {
    // If check fails, default to allowing navigation
  }

  next();
});

export default router;
