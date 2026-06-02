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

            本模块题库 <strong>{{ moduleQuota.count }}</strong> / {{ moduleQuota.target }} 题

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

              class="btn-primary"

              :disabled="!practiceUnlocked"

              @click="confirmStart"

            >

              {{ practiceUnlocked ? '开始练习' : '购课后解锁' }}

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

})

onActivated(() => loadAccess())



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



  const cat = categories.value.find((c) => c.id === activeCategory.value)

  const catName = cat?.name ?? ''



  try {

    await ElMessageBox.confirm(

      `即将开始「${activeModule.value}」练习，共 ${sessionSize.value} 题。\n答题时将进入专注模式，无法切换其他模块。确定开始吗？`,

      '开始练习',

      {

        confirmButtonText: '开始答题',

        cancelButtonText: '取消',

        type: 'info',

        customClass: 'practice-confirm-box',

      },

    )

    router.push({

      path: '/practice/session',

      query: {

        category: activeCategory.value,

        module: activeModule.value,

        categoryName: catName,

      },

    })

  } catch {

    /* 用户取消 */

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


