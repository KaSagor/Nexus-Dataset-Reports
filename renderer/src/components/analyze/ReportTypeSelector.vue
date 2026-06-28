<template>
  <div class="report-selector-grid">
    <div
      v-for="type in types"
      :key="type.id"
      class="type-card"
      :class="{ selected: selectedId === type.id }"
      @click="$emit('select', type.id)"
    >
      <span class="type-icon">{{ type.icon }}</span>
      <h4>{{ type.title }}</h4>
      <p>{{ type.description }}</p>
    </div>
  </div>
</template>

<script setup>
defineProps({
  selectedId: {
    type: String,
    default: 'sales'
  }
});

defineEmits(['select']);

const types = [
  { id: 'sales', icon: '📈', title: 'Monthly Sales Report', description: 'Top performing policies, regional sales gaps, and growth trends.' },
  { id: 'feedback', icon: '💬', title: 'Customer Feedback Summary', description: 'Sentiment breakdown, recurring complaint themes, and satisfaction metrics.' },
  { id: 'renewal', icon: '⏳', title: 'Overdue Policy Renewal', description: 'Filter past-due premium accounts and generate automated reminder targets.' },
  { id: 'custom', icon: '⚙️', title: 'Custom Intelligence Audit', description: 'Flexible report driven by your custom natural language prompt.' }
];
</script>

<style scoped>
.report-selector-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: var(--space-4);
  margin-top: var(--space-3);
}

.type-card {
  background-color: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: var(--space-4);
  cursor: pointer;
  transition: all var(--transition-fast);
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.type-card:hover {
  border-color: var(--color-primary);
  background-color: var(--color-surface-2);
}

.type-card.selected {
  border-color: var(--color-primary);
  background-color: rgba(0, 201, 167, 0.08);
  box-shadow: var(--shadow-glow);
}

.type-icon {
  font-size: 28px;
}

.type-card h4 {
  font-size: var(--font-size-base);
  font-weight: 600;
}

.type-card p {
  font-size: var(--font-size-xs);
  color: var(--color-text-muted);
}
</style>
