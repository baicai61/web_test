<template>
  <div class="session-page">
    <header class="session-header">
      <button type="button" class="exit-btn" @click="tryExit">← 退出</button>
      <div class="header-center">
        <span class="module-label">{{ moduleTitle }}</span>
        <span class="progress-text">{{ currentIndex + 1 }} / {{ questions.length }}</span>
      </div>
      <span class="timer-hint">专注模式</span>
    </header>

    <div class="progress-track">
      <div class="progress-fill" :style="{ width: progressPercent + '%' }" />
    </div>

    <main class="session-main page-container">
      <div v-if="loading" class="loading-box">
        <el-skeleton :rows="6" animated />
      </div>

      <div v-else-if="finished" class="result-panel">
        <div class="score-ring">{{ accuracy }}%</div>
        <h2>本次练习完成</h2>
        <p>答对 {{ correctCount }} / {{ questions.length }} 题</p>
        <div class="result-actions">
          <button class="btn-primary" @click="retry">再练一遍</button>
          <button class="btn-ghost" @click="goBack">返回题库</button>
        </div>
      </div>

      <article v-else-if="currentQ && detail" class="question-panel">
        <p class="stem">{{ detail.stem }}</p>
        <div class="options">
          <button
            v-for="(opt, i) in detail.options"
            :key="i"
            type="button"
            class="option"
            :class="optionClass(i)"
            :disabled="answered"
            @click="selectOption(i)"
          >
            <span class="opt-label">{{ String.fromCharCode(65 + i) }}</span>
            <span class="opt-text">{{ opt }}</span>
          </button>
        </div>

        <div v-if="answered && lastResult" class="explain">
          <p :class="lastResult.correct ? 'ok' : 'fail'">
            {{ lastResult.correct ? '✓ 回答正确' : '✗ 回答错误' }}
          </p>
          <p>{{ lastResult.explanation }}</p>
        </div>

        <div class="panel-actions">
          <button
            v-if="answered && currentIndex < questions.length - 1"
            class="btn-primary"
            @click="nextQuestion"
          >
            下一题
          </button>
          <button
            v-else-if="answered && currentIndex >= questions.length - 1"
            class="btn-primary"
            @click="finishQuiz"
          >
            查看成绩
          </button>
        </div>
      </article>
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { onBeforeRouteLeave, useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { practiceApi } from '@/api/course'

const route = useRoute()
const router = useRouter()

const category = computed(() => String(route.query.category || ''))
const moduleTitle = computed(() => String(route.query.module || '练习'))
const loading = ref(true)
const questions = ref<Array<{ id: number; module: string; stem: string }>>([])
const detail = ref<{ stem: string; options: string[] } | null>(null)
const currentIndex = ref(0)
const answers = ref<Record<string, number>>({})
const answered = ref(false)
const selected = ref(-1)
const lastResult = ref<{ correct: boolean; explanation: string; answer?: number } | null>(null)
const submitResults = ref<Array<{ questionId: number; correct: boolean; explanation: string; answer: number }>>([])
const finished = ref(false)
const inProgress = ref(false)

const currentQ = computed(() => questions.value[currentIndex.value])
const correctCount = computed(() => submitResults.value.filter((r) => r.correct).length)
const accuracy = computed(() =>
  questions.value.length ? Math.round((correctCount.value / questions.value.length) * 100) : 0,
)
const progressPercent = computed(() =>
  questions.value.length ? Math.round(((currentIndex.value + (answered.value ? 1 : 0)) / questions.value.length) * 100) : 0,
)

function resetSessionState() {
  loading.value = true
  finished.value = false
  inProgress.value = false
  currentIndex.value = 0
  answers.value = {}
  answered.value = false
  selected.value = -1
  lastResult.value = null
  submitResults.value = []
  questions.value = []
  detail.value = null
}

async function initSession() {
  resetSessionState()
  if (!category.value || !moduleTitle.value) {
    router.replace('/practice')
    return
  }
  try {
    const access = await practiceApi.access()
    if (!access.unlocked) {
      ElMessage.warning('请先购买任意一门课程以解锁刷题')
      router.replace('/practice')
      return
    }
    const data = await practiceApi.questions({
      category: category.value,
      module: moduleTitle.value,
    })
    if (!data.items.length) {
      ElMessage.error('该模块暂无题目')
      router.replace('/practice')
      return
    }
    questions.value = data.items
    inProgress.value = true
    await loadDetail()
  } catch (e: unknown) {
    const msg = e instanceof Error ? e.message : '加载失败'
    ElMessage.error(msg)
    router.replace('/practice')
  } finally {
    loading.value = false
  }
}

watch(
  () => [route.query.category, route.query.module] as const,
  () => initSession(),
  { immediate: true },
)

async function loadDetail() {
  if (!currentQ.value) return
  detail.value = await practiceApi.detail(currentQ.value.id)
  answered.value = false
  selected.value = -1
  lastResult.value = null
}

function selectOption(i: number) {
  if (answered.value || !currentQ.value) return
  selected.value = i
  answers.value[String(currentQ.value.id)] = i
  answered.value = true
}

function optionClass(i: number) {
  if (!answered.value) return selected.value === i ? 'picked' : ''
  const r = lastResult.value
  if (!r || r.answer === undefined) return selected.value === i ? 'picked' : ''
  if (i === r.answer) return 'correct'
  if (i === selected.value && !r.correct) return 'wrong'
  return ''
}

async function nextQuestion() {
  currentIndex.value++
  await loadDetail()
}

async function finishQuiz() {
  const res = await practiceApi.submit(answers.value)
  submitResults.value = res.results as typeof submitResults.value
  finished.value = true
  inProgress.value = false
}

async function retry() {
  finished.value = false
  currentIndex.value = 0
  answers.value = {}
  submitResults.value = []
  inProgress.value = true
  await loadDetail()
}

function goBack() {
  inProgress.value = false
  router.push('/practice')
}

async function tryExit() {
  if (!inProgress.value || finished.value) {
    goBack()
    return
  }
  try {
    await ElMessageBox.confirm('确定退出练习吗？当前进度不会保存。', '退出练习', {
      confirmButtonText: '退出',
      cancelButtonText: '继续答题',
      type: 'warning',
    })
    goBack()
  } catch {
    /* 继续答题 */
  }
}

onBeforeRouteLeave(async (_to, _from, next) => {
  if (!inProgress.value || finished.value) {
    next()
    return
  }
  try {
    await ElMessageBox.confirm('确定离开吗？当前练习进度不会保存。', '离开练习', {
      confirmButtonText: '离开',
      cancelButtonText: '继续答题',
      type: 'warning',
    })
    inProgress.value = false
    next()
  } catch {
    next(false)
  }
})

watch(answered, async (v) => {
  if (!v || !currentQ.value) return
  const res = await practiceApi.submit({
    [String(currentQ.value.id)]: answers.value[String(currentQ.value.id)],
  })
  const r = (res.results as Array<{ questionId: number; correct: boolean; explanation: string; answer: number }>)[0]
  if (r) lastResult.value = r
})
</script>

<style scoped>
.session-page {
  min-height: 100vh;
  background: var(--color-ink);
  color: #fff;
  display: flex;
  flex-direction: column;
}

.session-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 24px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}
.exit-btn {
  background: transparent;
  border: none;
  color: rgba(255, 255, 255, 0.75);
  font-size: 14px;
  cursor: pointer;
  padding: 8px 0;
}
.exit-btn:hover { color: var(--color-gold-light); }
.header-center {
  text-align: center;
  flex: 1;
}
.module-label {
  display: block;
  font-size: 15px;
  font-weight: 600;
  color: #fff;
}
.progress-text {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.5);
  margin-top: 4px;
  display: block;
}
.timer-hint {
  font-size: 11px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--color-gold);
  font-weight: 600;
}

.progress-track {
  height: 4px;
  background: rgba(255, 255, 255, 0.1);
}
.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--color-gold-dark), var(--color-gold));
  transition: width 0.35s ease;
}

.session-main {
  flex: 1;
  padding: 32px 24px 48px;
  max-width: 720px;
  margin: 0 auto;
  width: 100%;
}

.loading-box {
  background: var(--color-surface-elevated);
  border-radius: var(--radius-xl);
  padding: 32px;
}

.question-panel,
.result-panel {
  background: var(--color-surface-elevated);
  color: var(--color-text);
  border-radius: var(--radius-xl);
  padding: 32px 28px;
  box-shadow: var(--shadow-lg);
}

.stem {
  font-size: 20px;
  line-height: 1.65;
  font-family: var(--font-display);
  margin-bottom: 28px;
}

.options {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.option {
  display: flex;
  gap: 14px;
  align-items: flex-start;
  text-align: left;
  padding: 16px 18px;
  border: 1.5px solid var(--color-border);
  border-radius: var(--radius-md);
  background: var(--color-surface);
  cursor: pointer;
  transition: var(--transition);
  width: 100%;
}
.option:hover:not(:disabled) { border-color: var(--color-gold); }
.option.picked { border-color: var(--color-gold-dark); background: rgba(201, 168, 76, 0.1); }
.option.correct { border-color: #2d8a4e; background: rgba(45, 138, 78, 0.08); }
.option.wrong { border-color: var(--color-crimson); background: rgba(192, 57, 43, 0.06); }
.option:disabled { cursor: default; }

.opt-label {
  width: 28px;
  height: 28px;
  flex-shrink: 0;
  border-radius: 50%;
  background: var(--color-ink);
  color: var(--color-gold);
  font-weight: 700;
  font-size: 13px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.option.correct .opt-label { background: #2d8a4e; color: #fff; }
.option.wrong .opt-label { background: var(--color-crimson); color: #fff; }

.explain {
  margin-top: 24px;
  padding: 16px 18px;
  background: var(--color-surface);
  border-radius: var(--radius-md);
  font-size: 14px;
  line-height: 1.7;
}
.explain .ok { color: #2d8a4e; font-weight: 600; margin-bottom: 8px; }
.explain .fail { color: var(--color-crimson); font-weight: 600; margin-bottom: 8px; }

.panel-actions { margin-top: 28px; }
.panel-actions .btn-primary {
  border: none;
  cursor: pointer;
  padding: 14px 36px;
  width: 100%;
  max-width: 280px;
}

.result-panel { text-align: center; padding: 48px 32px; }
.result-panel h2 { font-family: var(--font-display); margin-bottom: 8px; }
.result-panel p { color: var(--color-text-secondary); margin-bottom: 28px; }

.score-ring {
  width: 120px;
  height: 120px;
  margin: 0 auto 24px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--color-gold) 0%, var(--color-gold-dark) 100%);
  color: var(--color-ink);
  font-size: 36px;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-display);
}

.result-actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
  align-items: center;
}
.result-actions .btn-primary,
.result-actions .btn-ghost {
  min-width: 200px;
  padding: 12px 24px;
  cursor: pointer;
  border-radius: var(--radius-md);
}
.result-actions .btn-ghost {
  background: transparent;
  border: 1.5px solid var(--color-border);
  color: var(--color-text-secondary);
}
</style>
