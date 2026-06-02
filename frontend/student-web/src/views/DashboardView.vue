<template>
  <div class="dashboard-page page-section">
    <div class="page-container">
      <SectionTitle eyebrow="Dashboard" title="学习驾驶舱" subtitle="课程学习 + 刷题数据一屏掌握" />

      <div v-if="loading" class="loading-box">
        <el-skeleton :rows="8" animated />
      </div>

      <template v-else-if="data">
        <div class="action-banner" :class="data.suggestedAction">
          <div class="banner-icon">{{ actionIcon }}</div>
          <div class="banner-body">
            <h3>{{ actionTitle }}</h3>
            <p>{{ actionDesc }}</p>
          </div>
          <button class="btn-primary" @click="goAction">{{ actionCta }}</button>
        </div>

        <div class="stats-grid">
          <div class="stat-card">
            <span class="stat-label">今日刷题</span>
            <span class="stat-value">{{ data.todayAnswered }}</span>
            <span class="stat-unit">题</span>
          </div>
          <div class="stat-card">
            <span class="stat-label">错题待复习</span>
            <span class="stat-value">{{ data.wrongCount }}</span>
            <span class="stat-unit">题</span>
          </div>
          <div class="stat-card">
            <span class="stat-label">学习时长</span>
            <span class="stat-value">{{ data.video.studyMinutes }}</span>
            <span class="stat-unit">分钟</span>
          </div>
          <div class="stat-card highlight">
            <span class="stat-label">刷题正确率</span>
            <span class="stat-value">{{ data.practice?.accuracy ?? 0 }}</span>
            <span class="stat-unit">%</span>
          </div>
        </div>

        <div class="panels">
          <section class="panel">
            <h3>视频学习</h3>
            <div class="mini-stats">
              <div><strong>{{ data.video.purchasedCourses }}</strong><span>已购课程</span></div>
              <div><strong>{{ data.video.completedVideos }}</strong><span>完成课时</span></div>
              <div><strong>{{ data.video.streakDays }}</strong><span>连续打卡</span></div>
            </div>
            <button class="btn-secondary" @click="$router.push('/my-courses')">继续学习 →</button>
          </section>

          <section v-if="data.practiceUnlocked && data.practice" class="panel">
            <h3>刷题概览</h3>
            <div class="mini-stats">
              <div><strong>{{ data.practice.totalAnswered }}</strong><span>累计答题</span></div>
              <div><strong>{{ data.practice.sessionsCount }}</strong><span>完成练习</span></div>
              <div><strong>{{ data.practice.wrongCount }}</strong><span>错题本</span></div>
            </div>
            <div class="quick-btns">
              <button class="btn-secondary" @click="$router.push('/practice')">智能推题</button>
              <button class="btn-ghost" @click="$router.push('/practice/mock-exam')">模考</button>
            </div>
          </section>

          <section v-else class="panel locked">
            <h3>刷题未解锁</h3>
            <p>购买任意一门课程即可解锁 365 道测试题库与 AI 推题</p>
            <button class="btn-primary" @click="$router.push('/courses')">去选课</button>
          </section>
        </div>

        <section v-if="data.practice?.moduleStats?.length" class="module-panel">
          <h3>模块掌握度（按正确率升序）</h3>
          <div class="module-bars">
            <div v-for="m in data.practice.moduleStats.slice(0, 8)" :key="m.module" class="module-row">
              <span class="mod-name">{{ m.module }}</span>
              <div class="bar-track">
                <div class="bar-fill" :style="{ width: m.accuracy + '%' }" />
              </div>
              <span class="mod-acc">{{ m.accuracy }}%</span>
            </div>
          </div>
        </section>

        <section v-if="data.practice?.recentSessions?.length" class="recent-panel">
          <h3>最近练习</h3>
          <div v-for="s in data.practice.recentSessions" :key="s.sessionId" class="recent-row">
            <span class="recent-title">{{ s.title }}</span>
            <span class="recent-meta">{{ s.totalQuestions }} 题 · {{ s.accuracy }}%</span>
          </div>
        </section>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { learningApi } from '@/api/course'
import SectionTitle from '@/components/common/SectionTitle.vue'

const router = useRouter()
const loading = ref(true)
const data = ref<Awaited<ReturnType<typeof learningApi.dashboard>> | null>(null)

const actionMap: Record<string, { icon: string; title: string; desc: string; cta: string; path: string }> = {
  review_wrong: {
    icon: '📕',
    title: '今日建议：复习错题',
    desc: '错题本中有待巩固的题目，优先复习可快速提升正确率。',
    cta: '去错题本',
    path: '/practice/wrong-book',
  },
  daily_practice: {
    icon: '✨',
    title: '今日建议：智能推题',
    desc: '今日刷题量偏少，AI 已为你准备好个性化题单。',
    cta: '开始推题',
    path: '/practice',
  },
  mock_exam: {
    icon: '🏆',
    title: '今日建议：参加模考',
    desc: '整体正确率有提升空间，模考可帮你定位薄弱模块。',
    cta: '去模考',
    path: '/practice/mock-exam',
  },
  explore_courses: {
    icon: '📚',
    title: '开启你的学习之旅',
    desc: '选购系统班课程，解锁视频学习与智能刷题全功能。',
    cta: '浏览课程',
    path: '/courses',
  },
}

const currentAction = computed(() => actionMap[data.value?.suggestedAction ?? 'explore_courses'] ?? actionMap.explore_courses)
const actionIcon = computed(() => currentAction.value.icon)
const actionTitle = computed(() => currentAction.value.title)
const actionDesc = computed(() => currentAction.value.desc)
const actionCta = computed(() => currentAction.value.cta)

function goAction() {
  router.push(currentAction.value.path)
}

onMounted(async () => {
  try {
    data.value = await learningApi.dashboard()
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.dashboard-page { background: var(--color-surface); min-height: 60vh; padding-bottom: 80px; }
.loading-box { padding: 24px; background: #fff; border-radius: var(--radius-xl); }

.action-banner {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 24px 28px;
  margin-bottom: 28px;
  background: linear-gradient(135deg, var(--color-ink) 0%, var(--color-ink-soft) 100%);
  border-radius: var(--radius-xl);
  color: #fff;
}
.banner-icon { font-size: 36px; }
.banner-body { flex: 1; }
.banner-body h3 { font-family: var(--font-display); font-size: 18px; margin-bottom: 6px; }
.banner-body p { font-size: 14px; color: rgba(255,255,255,0.7); line-height: 1.5; }
.action-banner .btn-primary { flex-shrink: 0; border: none; cursor: pointer; padding: 12px 24px; border-radius: var(--radius-md); }

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 28px;
}
.stat-card {
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: 20px;
  text-align: center;
}
.stat-card.highlight { border-color: rgba(201,168,76,0.4); background: rgba(201,168,76,0.06); }
.stat-label { display: block; font-size: 13px; color: var(--color-text-muted); margin-bottom: 8px; }
.stat-value { font-family: var(--font-display); font-size: 32px; font-weight: 700; color: var(--color-ink); }
.stat-unit { font-size: 14px; color: var(--color-text-secondary); margin-left: 2px; }

.panels {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 28px;
}
.panel {
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  padding: 24px;
}
.panel h3 { font-size: 16px; margin-bottom: 16px; }
.panel.locked p { font-size: 14px; color: var(--color-text-muted); margin-bottom: 16px; }
.mini-stats { display: flex; gap: 24px; margin-bottom: 20px; }
.mini-stats div { text-align: center; }
.mini-stats strong { display: block; font-size: 24px; color: var(--color-gold-dark); }
.mini-stats span { font-size: 12px; color: var(--color-text-muted); }
.quick-btns { display: flex; gap: 12px; }
.btn-secondary, .btn-ghost { cursor: pointer; padding: 10px 18px; border-radius: var(--radius-md); font-size: 14px; }
.btn-ghost { background: transparent; border: 1px solid var(--color-border); color: var(--color-text-secondary); }

.module-panel, .recent-panel {
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  padding: 24px;
  margin-bottom: 20px;
}
.module-panel h3, .recent-panel h3 { margin-bottom: 16px; font-size: 16px; }
.module-row { display: grid; grid-template-columns: 140px 1fr 48px; align-items: center; gap: 12px; margin-bottom: 10px; }
.mod-name { font-size: 13px; color: var(--color-text-secondary); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.bar-track { height: 8px; background: var(--color-surface); border-radius: var(--radius-full); overflow: hidden; }
.bar-fill { height: 100%; background: linear-gradient(90deg, var(--color-gold-dark), var(--color-gold)); border-radius: var(--radius-full); }
.mod-acc { font-size: 13px; font-weight: 600; text-align: right; }

.recent-row {
  display: flex;
  justify-content: space-between;
  padding: 12px 0;
  border-bottom: 1px solid var(--color-border);
  font-size: 14px;
}
.recent-meta { color: var(--color-text-muted); }

@media (max-width: 768px) {
  .stats-grid { grid-template-columns: repeat(2, 1fr); }
  .panels { grid-template-columns: 1fr; }
  .action-banner { flex-direction: column; text-align: center; }
  .module-row { grid-template-columns: 100px 1fr 40px; }
}
</style>
