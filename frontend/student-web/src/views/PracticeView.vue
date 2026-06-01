<template>
  <div class="practice-page page-section">
    <div class="page-container">
      <SectionTitle eyebrow="Practice" title="智能刷题" subtitle="对标粉笔/华图，行测申论面试专项练习" />

      <div class="practice-layout">
        <aside class="side-panel">
          <div
            v-for="cat in categories"
            :key="cat.id"
            class="cat-item"
            :class="{ active: activeCategory === cat.id }"
            @click="selectCategory(cat)"
          >
            <span class="cat-icon">{{ cat.icon }}</span>
            <span>{{ cat.name }}</span>
          </div>
        </aside>

        <div class="main-panel">
          <div class="module-chips">
            <button
              v-for="m in activeModules"
              :key="m"
              class="chip"
              :class="{ active: activeModule === m }"
              @click="activeModule = m; loadQuestions()"
            >
              {{ m }}
            </button>
          </div>

          <div v-if="!started && questions.length" class="quiz-start">
            <p>本组共 <strong>{{ questions.length }}</strong> 题，限时建议 15 分钟</p>
            <button class="btn-primary" @click="startQuiz">开始练习</button>
          </div>

          <div v-else-if="started && currentQ" class="quiz-card">
            <div class="quiz-meta">
              <span>{{ currentIndex + 1 }} / {{ questions.length }}</span>
              <span class="module-tag">{{ currentQ.module }}</span>
            </div>
            <h3 class="stem">{{ detail?.stem || currentQ.stem }}</h3>
            <div class="options">
              <button
                v-for="(opt, i) in detail?.options || []"
                :key="i"
                class="option"
                :class="optionClass(i)"
                :disabled="answered"
                @click="selectOption(i)"
              >
                <span class="opt-label">{{ String.fromCharCode(65 + i) }}</span>
                <span>{{ opt }}</span>
              </button>
            </div>
            <div v-if="answered && lastResult" class="explain">
              <p :class="lastResult.correct ? 'ok' : 'fail'">
                {{ lastResult.correct ? '✓ 回答正确' : '✗ 回答错误' }}
              </p>
              <p>{{ lastResult.explanation }}</p>
            </div>
            <div class="quiz-actions">
              <button v-if="answered && currentIndex < questions.length - 1" class="btn-primary" @click="nextQuestion">
                下一题
              </button>
              <button v-else-if="answered && currentIndex >= questions.length - 1" class="btn-primary" @click="finishQuiz">
                查看成绩
              </button>
            </div>
          </div>

          <div v-else-if="finished" class="result-card">
            <div class="score-ring">{{ accuracy }}%</div>
            <h3>练习完成</h3>
            <p>答对 {{ correctCount }} / {{ questions.length }} 题</p>
            <button class="btn-primary" @click="resetQuiz">再练一组</button>
          </div>

          <div v-else class="empty-state">
            <span class="empty-icon">📝</span>
            <p>请选择左侧科目开始刷题</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { practiceApi } from '@/api/course'
import SectionTitle from '@/components/common/SectionTitle.vue'

interface Cat {
  id: string
  name: string
  icon: string
  modules: string[]
}

const categories = ref<Cat[]>([])
const activeCategory = ref('')
const activeModule = ref('')
const activeModules = ref<string[]>([])
const questions = ref<Array<{ id: number; module: string; stem: string }>>([])
const detail = ref<{ stem: string; options: string[] } | null>(null)
const started = ref(false)
const finished = ref(false)
const currentIndex = ref(0)
const answers = ref<Record<string, number>>({})
const answered = ref(false)
const selected = ref(-1)
const lastResult = ref<{ correct: boolean; explanation: string } | null>(null)
const submitResults = ref<Array<{ questionId: number; correct: boolean; explanation: string }>>([])

const currentQ = computed(() => questions.value[currentIndex.value])
const correctCount = computed(() => submitResults.value.filter((r) => r.correct).length)
const accuracy = computed(() =>
  questions.value.length ? Math.round((correctCount.value / questions.value.length) * 100) : 0,
)

onMounted(async () => {
  const data = await practiceApi.categories()
  categories.value = data.items
  if (data.items.length) selectCategory(data.items[0])
})

function selectCategory(cat: Cat) {
  activeCategory.value = cat.id
  activeModules.value = cat.modules
  activeModule.value = cat.modules[0]
  resetQuiz()
  loadQuestions()
}

async function loadQuestions() {
  const data = await practiceApi.questions({
    category: activeCategory.value,
    module: activeModule.value,
    limit: 5,
  })
  questions.value = data.items
}

async function startQuiz() {
  started.value = true
  finished.value = false
  currentIndex.value = 0
  answers.value = {}
  await loadDetail()
}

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
  const r = submitResults.value.find((x) => x.questionId === currentQ.value?.id)
  if (!r) return selected.value === i ? 'picked' : ''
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
  started.value = false
}

function resetQuiz() {
  started.value = false
  finished.value = false
  currentIndex.value = 0
  answers.value = {}
  submitResults.value = []
}

watch(answered, async (v) => {
  if (!v || !currentQ.value) return
  const res = await practiceApi.submit({ [String(currentQ.value.id)]: answers.value[String(currentQ.value.id)] })
  const r = (res.results as Array<{ questionId: number; correct: boolean; explanation: string }>)[0]
  if (r) lastResult.value = r
})
</script>

<style scoped>
.practice-page { background: var(--color-surface); min-height: 60vh; padding-bottom: 80px; }

.practice-layout {
  display: grid;
  grid-template-columns: 220px 1fr;
  gap: 28px;
  align-items: start;
}

.side-panel {
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: 12px;
  position: sticky;
  top: calc(var(--header-height) + 24px);
}
.cat-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 16px;
  border-radius: var(--radius-md);
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  color: var(--color-text-secondary);
  transition: var(--transition);
}
.cat-item:hover { background: rgba(201, 168, 76, 0.08); }
.cat-item.active {
  background: var(--color-ink);
  color: #fff;
}
.cat-icon { font-size: 20px; }

.main-panel {
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  padding: 28px 32px;
  min-height: 400px;
}

.module-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 24px;
}
.chip {
  padding: 6px 16px;
  border: 1.5px solid var(--color-border);
  border-radius: var(--radius-full);
  background: var(--color-surface);
  font-size: 13px;
  cursor: pointer;
}
.chip.active {
  background: var(--color-ink);
  color: #fff;
  border-color: var(--color-ink);
}

.quiz-start, .result-card { text-align: center; padding: 48px 24px; }
.quiz-start p { margin-bottom: 24px; color: var(--color-text-secondary); }

.quiz-meta {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
  color: var(--color-text-muted);
  margin-bottom: 16px;
}
.module-tag {
  padding: 2px 10px;
  background: rgba(201, 168, 76, 0.15);
  border-radius: var(--radius-full);
  color: var(--color-gold-dark);
}
.stem { font-size: 18px; line-height: 1.6; margin-bottom: 24px; }

.options { display: flex; flex-direction: column; gap: 12px; }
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
}
.option:hover:not(:disabled) { border-color: var(--color-gold); }
.option.picked { border-color: var(--color-gold-dark); background: rgba(201, 168, 76, 0.08); }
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

.explain {
  margin-top: 20px;
  padding: 16px;
  background: var(--color-surface);
  border-radius: var(--radius-md);
  font-size: 14px;
  line-height: 1.7;
}
.explain .ok { color: #2d8a4e; font-weight: 600; }
.explain .fail { color: var(--color-crimson); font-weight: 600; }

.quiz-actions { margin-top: 24px; }
.quiz-actions .btn-primary { border: none; cursor: pointer; padding: 12px 32px; }

.score-ring {
  width: 120px;
  height: 120px;
  margin: 0 auto 20px;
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

.empty-state { text-align: center; padding: 64px; color: var(--color-text-muted); }
.empty-icon { font-size: 48px; display: block; margin-bottom: 12px; }

@media (max-width: 768px) {
  .practice-layout { grid-template-columns: 1fr; }
  .side-panel { position: static; display: flex; overflow-x: auto; }
  .cat-item { flex-shrink: 0; }
}
</style>
