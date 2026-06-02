<template>
  <div class="mock-exam-page page-section">
    <div class="page-container">
      <SectionTitle eyebrow="Mock Exam" title="全真模考" subtitle="限时综合测试，检验真实掌握水平" />

      <div v-if="loading" class="loading-box"><el-skeleton :rows="5" animated /></div>

      <div v-else class="exam-grid">
        <article v-for="exam in exams" :key="exam.id" class="exam-card">
          <div class="exam-badge">{{ exam.questionCount }} 题</div>
          <h3>{{ exam.title }}</h3>
          <p>{{ exam.description }}</p>
          <div class="exam-meta">
            <span>⏱ {{ exam.durationMinutes }} 分钟</span>
          </div>
          <button class="btn-primary" :disabled="starting === exam.id" @click="startExam(exam.id)">
            {{ starting === exam.id ? '准备中…' : '开始模考' }}
          </button>
        </article>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { practiceApi } from '@/api/course'
import SectionTitle from '@/components/common/SectionTitle.vue'

const router = useRouter()
const loading = ref(true)
const starting = ref('')
const exams = ref<Array<{ id: string; title: string; description: string; durationMinutes: number; questionCount: number }>>([])

onMounted(async () => {
  try {
    const data = await practiceApi.mockExams()
    exams.value = data.items
  } finally {
    loading.value = false
  }
})

async function startExam(examId: string) {
  const exam = exams.value.find((e) => e.id === examId)
  if (!exam) return
  try {
    await ElMessageBox.confirm(
      `即将开始「${exam.title}」，共 ${exam.questionCount} 题，限时 ${exam.durationMinutes} 分钟。\n进入后将开启专注模式。`,
      '开始模考',
      { confirmButtonText: '开始', cancelButtonText: '取消', type: 'info' },
    )
    starting.value = examId
    const data = await practiceApi.startMockExam(examId)
    router.push({
      path: '/practice/session',
      query: {
        sessionId: String(data.sessionId),
        title: data.title,
        duration: String(data.durationMinutes),
        mode: 'mock_exam',
      },
    })
  } catch (e: unknown) {
    if (e !== 'cancel' && e !== 'close') {
      ElMessage.error(e instanceof Error ? e.message : '启动失败')
    }
  } finally {
    starting.value = ''
  }
}
</script>

<style scoped>
.mock-exam-page { background: var(--color-surface); min-height: 60vh; padding-bottom: 80px; }
.loading-box { padding: 24px; background: #fff; border-radius: var(--radius-xl); }

.exam-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}
.exam-card {
  position: relative;
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  padding: 28px 24px;
  display: flex;
  flex-direction: column;
}
.exam-badge {
  position: absolute;
  top: 16px;
  right: 16px;
  font-size: 12px;
  font-weight: 700;
  padding: 4px 10px;
  background: var(--color-ink);
  color: var(--color-gold);
  border-radius: var(--radius-full);
}
.exam-card h3 {
  font-family: var(--font-display);
  font-size: 18px;
  margin-bottom: 10px;
  padding-right: 60px;
}
.exam-card p {
  font-size: 14px;
  color: var(--color-text-secondary);
  line-height: 1.6;
  flex: 1;
  margin-bottom: 16px;
}
.exam-meta { font-size: 13px; color: var(--color-text-muted); margin-bottom: 20px; }
.exam-card .btn-primary {
  width: 100%;
  border: none;
  cursor: pointer;
  padding: 12px;
  border-radius: var(--radius-md);
}
.exam-card .btn-primary:disabled { opacity: 0.6; cursor: not-allowed; }
</style>
