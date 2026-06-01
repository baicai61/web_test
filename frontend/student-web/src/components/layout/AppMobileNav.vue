<template>
  <nav class="mobile-nav">
    <router-link
      v-for="item in items"
      :key="item.path"
      :to="item.path"
      class="nav-item"
      :class="{ active: isActive(item.path) }"
    >
      <span class="icon">{{ item.icon }}</span>
      <span class="label">{{ item.label }}</span>
    </router-link>
  </nav>
</template>

<script setup lang="ts">
import { useRoute } from 'vue-router'

const route = useRoute()
const items = [
  { path: '/', icon: '🏠', label: '首页' },
  { path: '/courses', icon: '📚', label: '课程' },
  { path: '/practice', icon: '📝', label: '刷题' },
  { path: '/my-courses', icon: '🎓', label: '学习' },
  { path: '/profile', icon: '👤', label: '我的' },
]

function isActive(path: string) {
  if (path === '/') return route.path === '/'
  return route.path.startsWith(path)
}
</script>

<style scoped>
.mobile-nav {
  display: none;
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: 999;
  height: 64px;
  background: rgba(255, 255, 255, 0.96);
  backdrop-filter: blur(16px);
  border-top: 1px solid var(--color-border);
  padding-bottom: env(safe-area-inset-bottom);
}
.nav-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  text-decoration: none;
  color: var(--color-text-muted);
  font-size: 10px;
}
.nav-item.active { color: var(--color-gold-dark); font-weight: 600; }
.icon { font-size: 20px; }

@media (max-width: 960px) {
  .mobile-nav { display: flex; }
}
</style>
