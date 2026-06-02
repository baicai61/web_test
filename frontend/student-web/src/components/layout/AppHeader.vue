<template>
  <header class="header" :class="{ scrolled: isScrolled }">
    <div class="header-inner page-container">
      <div class="brand" @click="$router.push('/')">
        <div class="brand-mark">公</div>
        <div class="brand-text">
          <span class="brand-name">考公学堂</span>
          <span class="brand-tag">精品公考教育</span>
        </div>
      </div>

      <nav class="nav">
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="nav-link"
          :class="{ active: isActive(item.path) }"
        >
          {{ item.label }}
        </router-link>
      </nav>

      <div class="actions">
        <button class="menu-btn" aria-label="菜单" @click="menuOpen = !menuOpen">☰</button>
        <template v-if="userStore.token">
          <div class="user-chip" @click="$router.push('/profile')">
            <span class="avatar">{{ userStore.user?.username?.[0]?.toUpperCase() }}</span>
            <span class="username">{{ userStore.user?.username }}</span>
          </div>
          <button class="btn-logout" @click="userStore.logout()">退出</button>
        </template>
        <button v-else class="btn-login" @click="$router.push('/login')">登录 / 注册</button>
      </div>
    </div>

    <div v-if="menuOpen" class="mobile-menu">
      <router-link
        v-for="item in navItems"
        :key="item.path"
        :to="item.path"
        class="mobile-link"
        @click="menuOpen = false"
      >
        {{ item.label }}
      </router-link>
    </div>
  </header>
</template>

<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const userStore = useUserStore()
const isScrolled = ref(false)
const menuOpen = ref(false)

const navItems = [
  { path: '/', label: '首页' },
  { path: '/courses', label: '全部课程' },
  { path: '/practice', label: '智能刷题' },
  { path: '/dashboard', label: '学习驾驶舱' },
  { path: '/my-courses', label: '我的学习' },
  { path: '/cart', label: '购物车' },
]

function isActive(path: string) {
  if (path === '/') return route.path === '/'
  return route.path.startsWith(path)
}

function onScroll() {
  isScrolled.value = window.scrollY > 20
}

onMounted(() => window.addEventListener('scroll', onScroll))
onUnmounted(() => window.removeEventListener('scroll', onScroll))
</script>

<style scoped>
.header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  height: var(--header-height);
  transition: var(--transition);
  background: rgba(247, 248, 251, 0.85);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid transparent;
}
.header.scrolled {
  background: rgba(255, 255, 255, 0.92);
  border-bottom-color: var(--color-border);
  box-shadow: var(--shadow-sm);
}

.header-inner {
  display: flex;
  align-items: center;
  height: 100%;
  gap: 32px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  flex-shrink: 0;
}
.brand-mark {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, var(--color-ink) 0%, var(--color-ink-muted) 100%);
  color: var(--color-gold);
  font-family: var(--font-display);
  font-size: 20px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-md);
  border: 1px solid rgba(201, 168, 76, 0.3);
}
.brand-name {
  display: block;
  font-family: var(--font-display);
  font-size: 18px;
  font-weight: 600;
  color: var(--color-text);
  line-height: 1.2;
}
.brand-tag {
  display: block;
  font-size: 11px;
  color: var(--color-text-muted);
  letter-spacing: 0.08em;
}

.nav {
  display: flex;
  gap: 4px;
  flex: 1;
}
.nav-link {
  padding: 8px 14px;
  font-size: 14px;
  font-weight: 500;
  color: var(--color-text-secondary);
  border-radius: var(--radius-full);
  transition: var(--transition);
}
.nav-link:hover { color: var(--color-text); background: rgba(10, 15, 26, 0.04); }
.nav-link.active {
  color: var(--color-ink);
  background: rgba(201, 168, 76, 0.12);
  font-weight: 600;
}

.actions {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
}

.menu-btn {
  display: none;
  background: none;
  border: none;
  font-size: 22px;
  cursor: pointer;
  padding: 8px;
}

.user-chip {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}
.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--color-gold) 0%, var(--color-gold-dark) 100%);
  color: var(--color-ink);
  font-weight: 700;
  font-size: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.username { font-size: 14px; font-weight: 500; color: var(--color-text-secondary); }

.btn-login {
  padding: 10px 22px;
  background: var(--color-ink);
  color: #fff;
  border: none;
  border-radius: var(--radius-full);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: var(--transition);
}
.btn-login:hover { background: var(--color-ink-soft); transform: translateY(-1px); }

.btn-logout {
  padding: 8px 16px;
  background: transparent;
  border: 1px solid var(--color-border-strong);
  border-radius: var(--radius-full);
  font-size: 13px;
  color: var(--color-text-secondary);
  cursor: pointer;
}
.btn-logout:hover { border-color: var(--color-crimson); color: var(--color-crimson); }

.mobile-menu {
  display: none;
  flex-direction: column;
  padding: 12px 24px 20px;
  background: #fff;
  border-bottom: 1px solid var(--color-border);
}
.mobile-link {
  padding: 14px 0;
  font-size: 15px;
  font-weight: 500;
  color: var(--color-text);
  border-bottom: 1px solid var(--color-border);
}

@media (max-width: 960px) {
  .nav { display: none; }
  .brand-tag, .username, .btn-logout { display: none; }
  .menu-btn { display: block; }
  .mobile-menu { display: flex; }
}
</style>
