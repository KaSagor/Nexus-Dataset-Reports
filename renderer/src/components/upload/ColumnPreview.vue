<template>
  <div class="column-preview-container card">
    <div class="preview-header">
      <div>
        <h3>Dataset Schema Preview</h3>
        <p class="summary-stats">
          <strong>{{ uploadData.row_count.toLocaleString() }}</strong> rows • 
          <strong>{{ uploadData.col_count }}</strong> columns
        </p>
      </div>
      <button class="btn-primary" @click="$emit('start-analysis')">
        Proceed to AI Analysis →
      </button>
    </div>

    <div class="table-wrapper">
      <table class="schema-table">
        <thead>
          <tr>
            <th>Column Name</th>
            <th>Inferred Type</th>
            <th>Missing Data %</th>
            <th>Unique Values</th>
            <th>Sample Values</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="col in uploadData.columns" :key="col.name">
            <td class="col-name">{{ col.name }}</td>
            <td><span class="dtype-badge">{{ col.dtype }}</span></td>
            <td>
              <span class="null-badge" :class="getNullSeverity(col.null_pct)">
                {{ col.null_pct }}%
              </span>
            </td>
            <td>{{ col.unique_count.toLocaleString() }}</td>
            <td class="sample-cell">
              <span v-for="(sample, idx) in col.sample_values" :key="idx" class="sample-tag">
                {{ sample }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
defineProps({
  uploadData: {
    type: Object,
    required: true
  }
});

defineEmits(['start-analysis']);

function getNullSeverity(pct) {
  if (pct === 0) return 'null-zero';
  if (pct < 15) return 'null-low';
  return 'null-high';
}
</script>

<style scoped>
.column-preview-container {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
  margin-top: var(--space-5);
}

.preview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.summary-stats {
  font-size: var(--font-size-sm);
  color: var(--color-text-muted);
  margin-top: var(--space-1);
}

.table-wrapper {
  overflow-x: auto;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
}

.schema-table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
  font-size: var(--font-size-sm);
}

.schema-table th, .schema-table td {
  padding: var(--space-3) var(--space-4);
  border-bottom: 1px solid var(--color-border);
}

.schema-table th {
  background-color: var(--color-surface-2);
  color: var(--color-text-muted);
  font-weight: 600;
}

.col-name {
  font-weight: 600;
  color: var(--color-text);
}

.dtype-badge {
  background-color: var(--color-surface-2);
  border: 1px solid var(--color-border);
  padding: 2px 8px;
  border-radius: var(--radius-sm);
  font-family: monospace;
  font-size: var(--font-size-xs);
}

.null-badge {
  padding: 2px 8px;
  border-radius: var(--radius-sm);
  font-weight: 600;
  font-size: var(--font-size-xs);
}

.null-zero { background-color: rgba(34, 197, 94, 0.15); color: var(--color-success); }
.null-low { background-color: rgba(245, 158, 11, 0.15); color: var(--color-warning); }
.null-high { background-color: rgba(239, 68, 68, 0.15); color: var(--color-danger); }

.sample-cell {
  display: flex;
  gap: var(--space-1);
  flex-wrap: wrap;
}

.sample-tag {
  background-color: var(--color-surface-2);
  padding: 2px 6px;
  border-radius: 4px;
  font-size: var(--font-size-xs);
  color: var(--color-text-muted);
  max-width: 150px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>
