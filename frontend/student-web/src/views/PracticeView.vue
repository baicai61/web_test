<template>

  <div class="practice-page page-section">

    <div class="page-container">

      <SectionTitle

        eyebrow="Practice"

        title="智能刷题"

        :subtitle="frameworkSubtitle"

      />



      <div v-if="accessLoaded && !practiceUnlocked" class="unlock-banner">

        <div class="unlock-icon">🔒</div>

        <div class="unlock-body">

          <h3>购买任意一门课程，解锁全部 {{ framework?.total ?? 365 }} 道题</h3>

          <p>题库涵盖测试基础、用例设计、自动化、接口、性能等 15 个模块，购课后即可畅刷。</p>

          <div class="unlock-actions">

            <button v-if="!userStore.token" class="btn-primary" @click="$router.push('/login')">登录后购课</button>

            <button v-else class="btn-primary" @click="$router.push('/courses')">去选课购买</button>

            <button v-if="userStore.token" class="btn-ghost" @click="$router.push('/my-courses')">查看已购课程</button>

          </div>

        </div>

      </div>



      <div v-else-if="practiceUnlocked" class="unlocked-tip">

        <span class="tip-badge">已解锁</span>

        已购 {{ accessInfo?.purchasedCourseCount ?? 1 }} 门课程 · 全部模块题目已开放

      </div>



      <div v-if="practiceUnlocked && userStore.token" class="smart-panel">

        <div class="smart-header">

          <h3>AI 智能推题</h3>

          <span v-if="recommendReason" class="smart-reason">{{ recommendReason }}</span>

          <p class="smart-note">跨模块个性化 {{ recommendCount }} 题，与本模块「开始练习」不同</p>

        </div>

        <div class="smart-actions">

          <button class="btn-primary smart-btn" :disabled="recommendLoading" @click="startRecommend">

            {{ recommendLoading ? '生成中…' : `智能推题 · ${recommendCount} 题` }}

          </button>

          <button class="btn-ghost" @click="$router.push('/practice/wrong-book')">错题本</button>

          <button class="btn-ghost" @click="$router.push('/practice/mock-exam')">模考</button>

          <button class="btn-ghost" @click="$router.push('/dashboard')">驾驶舱</button>

        </div>

      </div>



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

              @click="selectModule(m)"

            >

              {{ m }}

            </button>

          </div>



          <div v-if="moduleQuota" class="module-meta">

            本模块共 <strong>{{ moduleQuota.count }}</strong> 道题

            <span v-if="moduleQuota.count !== moduleQuota.target" class="quota-warn">

              （规划 {{ moduleQuota.target }} 题，题库补齐中）

            </span>

          </div>



          <div
            v-if="canStart"
            :key="`${activeCategory}-${activeModule}`"
            class="quiz-start"
          >

            <p class="start-module">当前模块：{{ activeModule }}</p>

            <p class="start-desc">

              本模块共 <strong>{{ sessionSize }}</strong> 题，将全部练完

              · 建议用时约 {{ suggestedMinutes }} 分钟

            </p>

            <p class="start-hint">开始后将进入专注答题页，中途不会切换模块</p>

            <button

              class="btn-primary module-start-btn"

              :disabled="!practiceUnlocked"

              @click="confirmStart"

            >

              {{ practiceUnlocked ? `开始练习 · 全部 ${sessionSize} 题` : '购课后解锁' }}

            </button>

          </div>



          <div v-else class="empty-state">

            <span class="empty-icon">📝</span>

            <p>请选择左侧分类与上方模块</p>

          </div>

        </div>

      </div>

    </div>

  </div>

</template>



<script setup lang="ts">

import { computed, onActivated, onMounted, ref } from 'vue'

import { useRouter } from 'vue-router'

import { ElMessage, ElMessageBox } from 'element-plus'

import { practiceApi } from '@/api/course'

import SectionTitle from '@/components/common/SectionTitle.vue'

import { useUserStore } from '@/stores/user'



interface Cat {

  id: string

  name: string

  icon: string

  modules: string[]

}



const router = useRouter()

const userStore = useUserStore()



const categories = ref<Cat[]>([])

const framework = ref<{

  total: number

  categories: Array<{

    id: string

    name: string

    count: number

    modules: Array<{ name: string; target: number; count: number }>

  }>

} | null>(null)

const accessInfo = ref<{ unlocked: boolean; purchasedCourseCount: number } | null>(null)

const accessLoaded = ref(false)

const activeCategory = ref('')

const activeModule = ref('')

const activeModules = ref<string[]>([])

const recommendLoading = ref(false)

const recommendReason = ref('')

const recommendCount = 10

const practiceUnlocked = computed(() => accessInfo.value?.unlocked === true)

const canStart = computed(() => Boolean(moduleQuota.value && moduleQuota.value.count > 0))

const sessionSize = computed(() => moduleQuota.value?.count ?? 0)

const suggestedMinutes = computed(() =>
  sessionSize.value ? Math.max(5, Math.ceil(sessionSize.value * 1.2)) : 0,
)



const frameworkSubtitle = computed(() => {

  const total = framework.value?.total ?? 365

  return `软件测试 MVP 题库 · 共 ${total} 题 · 基础 / 用例 / 自动化 / 接口 / 性能`

})



const moduleQuota = computed(() => {

  if (!framework.value || !activeModule.value) return null

  const cat = framework.value.categories.find((c) => c.id === activeCategory.value)

  const mod = cat?.modules.find((m) => m.name === activeModule.value)

  return mod ? { target: mod.target, count: mod.count } : null

})



onMounted(async () => {

  const [cats, fw] = await Promise.all([practiceApi.categories(), practiceApi.framework()])

  categories.value = cats.items

  framework.value = fw

  await loadAccess()

  if (cats.items.length) selectCategory(cats.items[0])

  if (userStore.token) loadRecommendPreview()

})

onActivated(() => {
  loadAccess()
  if (userStore.token && practiceUnlocked.value) loadRecommendPreview()
})

async function loadRecommendPreview() {
  try {
    const data = await practiceApi.recommend({ count: recommendCount, strategy: 'smart' })
    recommendReason.value = data.reason
  } catch {
    recommendReason.value = ''
  }
}



async function loadAccess() {

  try {

    if (userStore.token) {

      accessInfo.value = await practiceApi.access()

    } else {

      accessInfo.value = { unlocked: false, purchasedCourseCount: 0 }

    }

  } catch {

    accessInfo.value = { unlocked: false, purchasedCourseCount: 0 }

  } finally {

    accessLoaded.value = true

  }

}



function selectCategory(cat: Cat) {

  activeCategory.value = cat.id

  activeModules.value = cat.modules

  activeModule.value = cat.modules[0]

}



function selectModule(m: string) {

  activeModule.value = m

}



async function confirmStart() {

  if (!practiceUnlocked.value) {

    if (!userStore.token) {

      router.push('/login')

      return

    }

    ElMessage.warning('请先购买任意一门课程')

    router.push('/courses')

    return

  }



  try {

    await ElMessageBox.confirm(

      `即将开始「${activeModule.value}」全部 ${sessionSize.value} 题。\n答题时将进入专注模式，完成后自动保存记录。`,

      '开始练习',

      {

        confirmButtonText: '开始答题',

        cancelButtonText: '取消',

        type: 'info',

        customClass: 'practice-confirm-box',

      },

    )

    const session = await practiceApi.startModule({

      category: activeCategory.value,

      module: activeModule.value,

    })

    if (session.total !== sessionSize.value) {

      ElMessage.warning(`题量已更新为 ${session.total} 题`)

    }

    router.push({

      path: '/practice/session',

      query: {

        sessionId: String(session.sessionId),

        title: activeModule.value,

        mode: 'module',

      },

    })

  } catch (e: unknown) {

    if (e !== 'cancel' && e !== 'close') {

      ElMessage.error(e instanceof Error ? e.message : '启动失败')

    }

  }

}



async function startRecommend() {

  if (!practiceUnlocked.value || !userStore.token) {

    router.push('/login')

    return

  }

  recommendLoading.value = true

  try {

    const data = await practiceApi.recommend({ count: recommendCount, strategy: 'smart' })

    recommendReason.value = data.reason

    if (!data.items.length) {

      ElMessage.info('暂无推荐题目，请先完成一些练习')

      return

    }

    await ElMessageBox.confirm(

      `AI 已为你准备 ${data.total} 道题。\n${data.reason}`,

      '智能推题',

      { confirmButtonText: '开始答题', cancelButtonText: '取消', type: 'info' },

    )

    router.push({

      path: '/practice/session',

      query: {

        mode: 'recommend',

        count: String(recommendCount),

        title: '智能推题',

      },

    })

  } catch (e: unknown) {

    if (e !== 'cancel' && e !== 'close') {

      ElMessage.error(e instanceof Error ? e.message : '推题失败')

    }

  } finally {

    recommendLoading.value = false

  }

}

</script>



<style scoped>

.practice-page { background: var(--color-surface); min-height: 60vh; padding-bottom: 80px; }



.unlock-banner {

  display: flex;

  gap: 20px;

  align-items: flex-start;

  padding: 24px 28px;

  margin-bottom: 28px;

  background: linear-gradient(135deg, var(--color-ink) 0%, var(--color-ink-soft) 100%);

  border-radius: var(--radius-xl);

  color: #fff;

}

.unlock-icon { font-size: 36px; line-height: 1; }

.unlock-body h3 {

  font-size: 17px;

  font-family: var(--font-display);

  margin-bottom: 8px;

}

.unlock-body p {

  font-size: 14px;

  color: rgba(255, 255, 255, 0.65);

  line-height: 1.6;

  margin-bottom: 16px;

}

.unlock-actions { display: flex; flex-wrap: wrap; gap: 12px; }

.unlock-actions .btn-ghost {

  border: 1px solid rgba(255, 255, 255, 0.35);

  color: #fff;

  background: transparent;

  padding: 10px 20px;

  border-radius: var(--radius-md);

  cursor: pointer;

}



.unlocked-tip {

  display: flex;

  align-items: center;

  gap: 10px;

  font-size: 13px;

  color: var(--color-text-secondary);

  margin-bottom: 20px;

  padding: 10px 16px;

  background: rgba(201, 168, 76, 0.1);

  border-radius: var(--radius-md);

  border: 1px solid rgba(201, 168, 76, 0.25);

}

.tip-badge {

  font-size: 11px;

  font-weight: 700;

  letter-spacing: 0.06em;

  padding: 2px 8px;

  background: var(--color-gold);

  color: var(--color-ink);

  border-radius: var(--radius-full);

}



.smart-panel {

  margin-bottom: 24px;

  padding: 20px 24px;

  background: linear-gradient(135deg, rgba(10,15,26,0.03) 0%, rgba(201,168,76,0.08) 100%);

  border: 1px solid rgba(201,168,76,0.25);

  border-radius: var(--radius-xl);

}

.smart-header { display: flex; align-items: center; gap: 12px; margin-bottom: 14px; flex-wrap: wrap; }

.smart-header h3 { font-family: var(--font-display); font-size: 16px; }

.smart-reason { font-size: 13px; color: var(--color-text-muted); }

.smart-note { font-size: 12px; color: var(--color-text-muted); margin-top: 4px; }

.smart-actions { display: flex; flex-wrap: wrap; gap: 10px; }

.smart-actions .btn-primary, .smart-actions .btn-ghost {

  padding: 10px 18px;

  border-radius: var(--radius-md);

  cursor: pointer;

  font-size: 14px;

}

.smart-actions .btn-ghost {

  background: transparent;

  border: 1px solid var(--color-border);

  color: var(--color-text-secondary);

}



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



.module-meta {

  font-size: 13px;

  color: var(--color-muted);

  margin-bottom: 12px;

}

.module-meta strong { color: var(--color-ink); }

.quota-warn { color: var(--color-crimson); font-size: 12px; margin-left: 6px; }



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



.quiz-start { text-align: center; padding: 48px 24px; }

.start-module {
  font-size: 15px;
  font-weight: 600;
  color: var(--color-ink);
  margin-bottom: 12px;
  font-family: var(--font-display);
}

.start-desc { margin-bottom: 8px; color: var(--color-text-secondary); font-size: 16px; }

.start-desc strong { color: var(--color-ink); font-size: 20px; }

.start-total { font-size: 14px; color: var(--color-text-muted); }

.start-hint {

  font-size: 13px;

  color: var(--color-text-muted);

  margin-bottom: 28px;

}

.quiz-start .btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }



.empty-state { text-align: center; padding: 64px; color: var(--color-text-muted); }

.empty-icon { font-size: 48px; display: block; margin-bottom: 12px; }



@media (max-width: 768px) {

  .practice-layout { grid-template-columns: 1fr; }

  .side-panel { position: static; display: flex; overflow-x: auto; }

  .cat-item { flex-shrink: 0; }

  .unlock-banner { flex-direction: column; }

}

</style>


