<template>
  <aside class="sidebar">
    <div class="brand">
      <img src="../../assets/branding/logo.png" alt="Nexus Logo" class="logo-img" />
      <div class="brand-text">
        <h1>{{ $t('app.title') }}</h1>
        <span>v1.0.0</span>
      </div>
    </div>

    <nav class="nav-links">
      <router-link to="/" class="nav-item" exact-active-class="active">
        <span class="nav-text">{{ $t('nav.dashboard') }}</span>
      </router-link>
      <router-link to="/upload" class="nav-item" active-class="active">
        <span class="nav-text">{{ $t('nav.upload') }}</span>
      </router-link>
      <router-link to="/drafts" class="nav-item" active-class="active">
        <span class="nav-text">{{ $t('nav.drafts') }}</span>
      </router-link>
      <router-link to="/settings" class="nav-item" active-class="active">
        <span class="nav-text">{{ $t('nav.settings') }}</span>
      </router-link>
    </nav>
  </aside>
</template>

<style scoped>
.sidebar {
  width: 260px;
  background-color: var(--color-surface);
  border-right: 1px solid var(--color-border);
  display: flex;
  flex-direction: column;
  height: 100%;
}

.brand {
  padding: var(--space-4);
  display: flex;
  align-items: center;
  gap: var(--space-3);
  border-bottom: 1px solid var(--color-border);
}

.logo-img {
  width: 38px;
  height: 38px;
  object-fit: contain;
  border-radius: var(--radius-sm);
}

.brand-text h1 {
  font-size: var(--font-size-base);
  font-weight: 700;
  line-height: 1.2;
}

.brand-text span {
  font-size: var(--font-size-xs);
  color: var(--color-text-muted);
}

.nav-links {
  padding: var(--space-4) var(--space-2);
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.nav-item {
  display: flex;
  align-items: center;
  padding: var(--space-3) var(--space-3);
  border-radius: var(--radius-sm);
  color: var(--color-text-muted);
  font-weight: 500;
  transition: all var(--transition-fast);
}

.nav-item:hover {
  background-color: var(--color-surface-2);
  color: var(--color-text);
}

.nav-item.active {
  background-color: rgba(0, 201, 167, 0.1);
  color: var(--color-primary);
}
</style>
