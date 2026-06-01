<template>
  <div class="my-courses-page page-section">
    <div class="page-container">
      <SectionTitle eyebrow="My Learning" title="我的学习" subtitle="已购课程，随时继续备考" />

      <div v-if="loading" class="loading-wrap">
        <el-skeleton :rows="4" animated />
      </div>

      <div v-else-if="error" class="empty-state error-state">
        <span class="empty-icon">⚠️</span>
        <h3>加载失败</h3>
        <p>{{ error }}</p>
        <p class="hint">请确认已启动后端（http://127.0.0.1:8000），并使用 demo / 123456 登录</p>
        <button class="btn-primary" @click="load">重试</button>
      </div>

      <div v-else-if="courses.length" class="learning-grid">
        <div
          v-for="c in courses"
          :key="c.courseId"
          class="learning-card"
          @click="$router.push(`/courses/${c.courseId}`)"
        >
          <div class="card-cover">
            <img :src="c.coverUrl || defaultCover" :alt="c.title" />
            <div class="play-overlay">
              <span class="play-btn">▶ 继续学习</span>
            </div>
          </div>
          <div class="card-body">
            <h4>{{ c.title }}</h4>
            <div class="progress-bar">
              <div class="progress-fill" :style="{ width: `${c.progressPercent ?? 0}%` }" />
            </div>
            <span class="progress-text">已学 {{ c.progressPercent ?? 0 }}%</span>
          </div>
        </div>
      </div>

      <div v-else class="empty-state">
        <span class="empty-icon">📖</span>
        <h3>还没有已购课程</h3>
        <p>购买课程后即可在此继续学习。演示账号 demo 购课后也会显示在这里。</p>
        <button class="btn-primary" @click="$router.push('/courses')">去选课</button>
        <button class="btn-secondary demo-btn" @click="goDemoCourse">试看课程 1（免费试看）</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { orderApi } from '@/api/course'
import SectionTitle from '@/components/common/SectionTitle.vue'

const router = useRouter()
const defaultCover = 'https://images.unsplash.com/photo-1434030216411-0b793f4b4173?w=400&h=225&fit=crop'
const courses = ref<Array<{ courseId: number; title: string; coverUrl?: string; progressPercent?: number }>>([])
const loading = ref(true)
const error = ref('')

async function load() {
  loading.value = true
  error.value = ''
  try {
    const data = await orderApi.myCourses()
    const items = data?.items ?? []
    courses.value = items.map((i: Record<string, unknown>) => ({
      courseId: Number(i.course_id ?? i.courseId),
      title: String(i.title ?? '未命名课程'),
      coverUrl: (i.cover_url ?? i.coverUrl) as string | undefined,
      progressPercent: Number(i.progress_percent ?? i.progressPercent ?? 0),
    }))
  } catch (e: unknown) {
    courses.value = []
    error.value = e instanceof Error ? e.message : '无法获取已购课程'
  } finally {
    loading.value = false
  }
}

function goDemoCourse() {
  router.push('/courses/1')
}

onMounted(load)
</script>

<style scoped>
.my-courses-page { background: var(--color-surface); min-height: 60vh; }

.loading-wrap { padding: 24px 0; }

.learning-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 28px;
}

.learning-card {
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  overflow: hidden;
  cursor: pointer;
  transition: var(--transition);
}
.learning-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg);
}
.learning-card:hover .play-overlay { opacity: 1; }
.learning-card:hover .card-cover img { transform: scale(1.05); }

.card-cover {
  position: relative;
  aspect-ratio: 16/9;
  overflow: hidden;
}
.card-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s ease;
}
.play-overlay {
  position: absolute;
  inset: 0;
  background: rgba(10, 15, 26, 0.55);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: var(--transition);
}
.play-btn {
  padding: 12px 24px;
  background: var(--color-gold);
  color: var(--color-ink);
  font-weight: 700;
  font-size: 14px;
  border-radius: var(--radius-full);
}

.card-body { padding: 20px 22px; }
.card-body h4 {
  font-size: 16px;
  margin-bottom: 16px;
  line-height: 1.4;
}
.progress-bar {
  height: 4px;
  background: var(--color-border);
  border-radius: 2px;
  overflow: hidden;
  margin-bottom: 8px;
}
.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--color-gold) 0%, var(--color-gold-dark) 100%);
  border-radius: 2px;
}
.progress-text { font-size: 12px; color: var(--color-text-muted); }

.empty-state {
  text-align: center;
  padding: 80px 24px;
  background: var(--color-surface-elevated);
  border-radius: var(--radius-xl);
  border: 1px dashed var(--color-border-strong);
}
.error-state { border-color: rgba(200, 80, 80, 0.35); }
.empty-icon { font-size: 64px; display: block; margin-bottom: 24px; opacity: 0.6; }
.empty-state h3 { font-size: 22px; margin-bottom: 8px; }
.empty-state p { color: var(--color-text-secondary); margin-bottom: 12px; }
.empty-state .hint { font-size: 13px; color: var(--color-text-muted); margin-bottom: 24px; }
.empty-state .btn-primary,
.empty-state .demo-btn {
  border: none;
  cursor: pointer;
  margin: 0 6px;
}
.demo-btn { margin-top: 12px; }

@media (max-width: 1024px) {
  .learning-grid { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 640px) {
  .learning-grid { grid-template-columns: 1fr; }
}
</style>
