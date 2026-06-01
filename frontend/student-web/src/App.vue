<template>
  <div class="app-shell" :class="{ 'no-header': isLoginPage }">
    <AppHeader v-if="!isLoginPage" />
    <main class="main-content" :class="{ 'login-layout': isLoginPage }">
      <router-view v-slot="{ Component }">
        <transition name="page" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
    <AppFooter v-if="!isAuthPage" />
    <AppMobileNav v-if="!isAuthPage" />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'
import AppMobileNav from '@/components/layout/AppMobileNav.vue'

const route = useRoute()
const isAuthPage = computed(() => route.path === '/login' || route.path === '/register')
</script>

<style scoped>
.app-shell {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}
.main-content {
  flex: 1;
  padding-top: var(--header-height);
}
.login-layout {
  padding-top: 0;
}
@media (max-width: 960px) {
  .main-content:not(.login-layout) {
    padding-bottom: 72px;
  }
}

.page-enter-active,
.page-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}
.page-enter-from {
  opacity: 0;
  transform: translateY(8px);
}
.page-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}
</style>
