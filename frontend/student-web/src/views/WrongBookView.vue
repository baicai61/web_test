<template>
  <div class="wrong-book-page page-section">
    <div class="page-container">
      <SectionTitle eyebrow="Wrong Book" title="错题本" :subtitle="subtitle" />

      <div v-if="loading" class="loading-box"><el-skeleton :rows="6" animated /></div>

      <div v-else-if="!items.length" class="empty-state">
        <span class="empty-icon">🎉</span>
        <h3>暂无错题</h3>
        <p>继续刷题，答错的题目会自动收录到这里</p>
        <button class="btn-primary" @click="$router.push('/practice')">去刷题</button>
      </div>

      <template v-else>
        <div class="toolbar">
          <span class="count">共 {{ items.length }} 道错题</span>
          <button class="btn-primary" @click="startReview">复习全部错题</button>
        </div>

        <div class="wrong-list">
          <article v-for="item in items" :key="item.questionId" class="wrong-item">
            <div class="item-body">
              <span class="module-tag">{{ item.module }}</span>
              <p class="stem">{{ item.stem }}</p>
              <span class="meta">错 {{ item.wrongCount }} 次</span>
            </div>
            <button class="btn-ghost" title="标记已掌握" @click="markMastered(item.questionId)">✓ 掌握</button>
          </article>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { practiceApi } from '@/api/course'
import SectionTitle from '@/components/common/SectionTitle.vue'

const router = useRouter()
const loading = ref(true)
const items = ref<Array<{ questionId: number; module: string; stem: string; wrongCount: number }>>([])

const subtitle = computed(() =>
  items.value.length ? '优先复习错题，快速巩固薄弱知识点' : '答错的题目会自动收录',
)

async function load() {
  loading.value = true
  try {
    const data = await practiceApi.wrongBook()
    items.value = data.items
  } finally {
    loading.value = false
  }
}

async function startReview() {
  try {
    const data = await practiceApi.startWrongBookSession()
    router.push({
      path: '/practice/session',
      query: { sessionId: String(data.sessionId), title: '错题复习' },
    })
  } catch (e: unknown) {
    ElMessage.error(e instanceof Error ? e.message : '启动失败')
  }
}

async function markMastered(questionId: number) {
  try {
    await practiceApi.markWrongMastered(questionId)
    items.value = items.value.filter((i) => i.questionId !== questionId)
    ElMessage.success('已标记为掌握')
  } catch (e: unknown) {
    ElMessage.error(e instanceof Error ? e.message : '操作失败')
  }
}

onMounted(load)
</script>

<style scoped>
.wrong-book-page { background: var(--color-surface); min-height: 60vh; padding-bottom: 80px; }
.loading-box { padding: 24px; background: #fff; border-radius: var(--radius-xl); }

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.count { font-size: 14px; color: var(--color-text-secondary); }
.toolbar .btn-primary { border: none; cursor: pointer; padding: 10px 20px; border-radius: var(--radius-md); }

.wrong-list { display: flex; flex-direction: column; gap: 12px; }
.wrong-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 18px 20px;
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
}
.item-body { flex: 1; min-width: 0; }
.module-tag {
  display: inline-block;
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  background: rgba(192,57,43,0.1);
  color: var(--color-crimson);
  border-radius: var(--radius-full);
  margin-bottom: 8px;
}
.stem { font-size: 15px; line-height: 1.5; margin-bottom: 6px; }
.meta { font-size: 12px; color: var(--color-text-muted); }
.btn-ghost {
  flex-shrink: 0;
  padding: 8px 14px;
  border: 1px solid var(--color-border);
  background: transparent;
  border-radius: var(--radius-md);
  cursor: pointer;
  font-size: 13px;
  color: var(--color-text-secondary);
}
.btn-ghost:hover { border-color: #2d8a4e; color: #2d8a4e; }

.empty-state { text-align: center; padding: 64px 24px; }
.empty-icon { font-size: 48px; display: block; margin-bottom: 12px; }
.empty-state h3 { margin-bottom: 8px; }
.empty-state p { color: var(--color-text-muted); margin-bottom: 24px; }
.empty-state .btn-primary { border: none; cursor: pointer; padding: 12px 28px; border-radius: var(--radius-md); }
</style>
