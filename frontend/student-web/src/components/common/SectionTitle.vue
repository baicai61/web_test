<template>
  <div class="section-title">
    <div class="left">
      <span v-if="eyebrow" class="eyebrow">{{ eyebrow }}</span>
      <h2 class="title">{{ title }}</h2>
      <p v-if="subtitle" class="subtitle">{{ subtitle }}</p>
    </div>
    <slot name="action" />
  </div>
</template>

<script setup lang="ts">
defineProps<{ title: string; subtitle?: string; eyebrow?: string }>()
</script>

<style scoped>
.section-title {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  margin-bottom: 36px;
  gap: 24px;
}
.eyebrow {
  display: block;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  color: var(--color-gold-dark);
  margin-bottom: 8px;
}
.title {
  font-size: 28px;
  color: var(--color-text);
  line-height: 1.3;
}
.subtitle {
  margin-top: 8px;
  font-size: 15px;
  color: var(--color-text-secondary);
  font-family: var(--font-body);
  font-weight: 400;
}
</style>
