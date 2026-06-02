<template>
  <div class="profile-page page-section">
    <div class="page-container">
      <SectionTitle eyebrow="Profile" title="个人中心" subtitle="学习数据与账号管理" />

      <div class="profile-grid">
        <div class="user-card">
          <div class="avatar-lg">{{ userStore.user?.username?.[0]?.toUpperCase() }}</div>
          <h3>{{ userStore.user?.username }}</h3>
          <p v-if="profile?.phone">手机 {{ profile.phone }}</p>
          <button class="btn-secondary" @click="userStore.logout(); $router.push('/login')">退出登录</button>
        </div>

        <div class="stats-card">
          <h4>学习概览</h4>
          <div class="stats">
            <div class="stat-item">
              <span class="num">{{ summary?.purchasedCourses ?? 0 }}</span>
              <span class="lbl">已购课程</span>
            </div>
            <div class="stat-item">
              <span class="num">{{ summary?.studyMinutes ?? 0 }}</span>
              <span class="lbl">学习分钟</span>
            </div>
            <div class="stat-item">
              <span class="num">{{ summary?.completedVideos ?? 0 }}</span>
              <span class="lbl">完成课时</span>
            </div>
            <div class="stat-item">
              <span class="num">{{ summary?.streakDays ?? 0 }}</span>
              <span class="lbl">连续打卡</span>
            </div>
          </div>
        </div>
      </div>

      <div class="quick-links">
        <router-link v-for="link in links" :key="link.path" :to="link.path" class="link-card">
          <span class="link-icon">{{ link.icon }}</span>
          <div>
            <h4>{{ link.title }}</h4>
            <p>{{ link.desc }}</p>
          </div>
          <span class="arrow">→</span>
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { authApi, learningApi } from '@/api/course'
import SectionTitle from '@/components/common/SectionTitle.vue'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const profile = ref<{ phone?: string } | null>(null)
const summary = ref<{ purchasedCourses: number; studyMinutes: number; completedVideos: number; streakDays: number } | null>(null)

const links = [
  { path: '/dashboard', icon: '📊', title: '学习驾驶舱', desc: '刷题与课程数据总览' },
  { path: '/my-courses', icon: '📖', title: '我的学习', desc: '继续已购课程' },
  { path: '/practice', icon: '📝', title: '智能刷题', desc: 'AI 推题 + 365 题库' },
  { path: '/practice/wrong-book', icon: '📕', title: '错题本', desc: '复习错题巩固薄弱点' },
  { path: '/favorites', icon: '♡', title: '我的收藏', desc: '感兴趣的课程' },
  { path: '/orders', icon: '🧾', title: '订单记录', desc: '查看支付历史' },
]

onMounted(async () => {
  try {
    profile.value = await authApi.me()
    summary.value = await learningApi.summary()
  } catch {
    /* guest */
  }
})
</script>

<style scoped>
.profile-page { background: var(--color-surface); min-height: 60vh; padding-bottom: 80px; }

.profile-grid {
  display: grid;
  grid-template-columns: 280px 1fr;
  gap: 24px;
  margin-bottom: 32px;
}

.user-card, .stats-card {
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  padding: 32px;
}
.user-card { text-align: center; }
.avatar-lg {
  width: 72px;
  height: 72px;
  margin: 0 auto 16px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--color-gold), var(--color-gold-dark));
  color: var(--color-ink);
  font-size: 28px;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
}
.user-card h3 { margin-bottom: 8px; }
.user-card p { font-size: 13px; color: var(--color-text-muted); margin-bottom: 20px; }
.user-card .btn-secondary { width: 100%; cursor: pointer; }

.stats-card h4 { margin-bottom: 20px; font-size: 16px; }
.stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.stat-item { text-align: center; }
.stat-item .num {
  display: block;
  font-family: var(--font-display);
  font-size: 28px;
  font-weight: 700;
  color: var(--color-gold-dark);
}
.stat-item .lbl { font-size: 12px; color: var(--color-text-muted); }

.quick-links { display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; }
.link-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px 24px;
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  text-decoration: none;
  color: inherit;
  transition: var(--transition);
}
.link-card:hover { box-shadow: var(--shadow-md); border-color: rgba(201, 168, 76, 0.35); }
.link-icon { font-size: 28px; }
.link-card h4 { font-size: 15px; margin-bottom: 4px; }
.link-card p { font-size: 13px; color: var(--color-text-muted); }
.arrow { margin-left: auto; color: var(--color-text-muted); }

@media (max-width: 768px) {
  .profile-grid { grid-template-columns: 1fr; }
  .stats { grid-template-columns: repeat(2, 1fr); }
  .quick-links { grid-template-columns: 1fr; }
}
</style>
