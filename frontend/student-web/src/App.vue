<template>
  <div class="app-shell" :class="{ 'no-header': hideChrome, 'immersive': isImmersive }">
    <AppHeader v-if="!hideChrome" />
    <main class="main-content" :class="{ 'login-layout': isLoginPage, 'immersive-layout': isImmersive }">
      <router-view v-slot="{ Component }">
        <transition name="page" mode="out-in">
          <component :is="Component" :key="route.fullPath" />
        </transition>
      </router-view>
    </main>
    <AppFooter v-if="showSiteChrome" />
    <AppMobileNav v-if="showSiteChrome" />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'
import AppMobileNav from '@/components/layout/AppMobileNav.vue'

const route = useRoute()
const isLoginPage = computed(() => route.path === '/login' || route.path === '/register')
const isImmersive = computed(() => Boolean(route.meta.immersive))
const hideChrome = computed(() => isLoginPage.value || isImmersive.value)
const showSiteChrome = computed(() => !isLoginPage.value && !isImmersive.value)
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
.login-layout,
.immersive-layout {
  padding-top: 0;
}
.immersive-layout {
  padding-bottom: 0;
}
@media (max-width: 960px) {
  .main-content:not(.login-layout):not(.immersive-layout) {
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
