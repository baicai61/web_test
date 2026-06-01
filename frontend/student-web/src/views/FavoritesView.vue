<template>
  <div class="favorites-page page-section">
    <div class="page-container">
      <SectionTitle eyebrow="Favorites" title="我的收藏" subtitle="感兴趣的课程，随时加入学习" />

      <div v-if="items.length" class="course-grid">
        <CourseCard
          v-for="c in items"
          :key="c.courseId"
          :course="mapCourse(c)"
          @click="$router.push(`/courses/${c.courseId}`)"
        />
      </div>
      <div v-else class="empty-state">
        <span class="empty-icon">♡</span>
        <h3>还没有收藏</h3>
        <p>在课程详情页点击收藏即可添加</p>
        <button class="btn-primary" @click="$router.push('/courses')">去选课</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { tradeApi } from '@/api/course'
import CourseCard from '@/components/course/CourseCard.vue'
import SectionTitle from '@/components/common/SectionTitle.vue'

const items = ref<Array<{ courseId: number; title: string; coverUrl?: string; price: number }>>([])

function mapCourse(c: (typeof items.value)[0]) {
  return {
    id: c.courseId,
    title: c.title,
    cover_url: c.coverUrl,
    price: c.price,
    trial_seconds: 300,
  }
}

onMounted(async () => {
  const data = await tradeApi.getFavorites()
  items.value = data.items
})
</script>

<style scoped>
.favorites-page { background: var(--color-surface); min-height: 60vh; padding-bottom: 80px; }
.course-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 28px;
}
.empty-state {
  text-align: center;
  padding: 80px 24px;
  background: var(--color-surface-elevated);
  border-radius: var(--radius-xl);
  border: 1px dashed var(--color-border-strong);
}
.empty-icon { font-size: 64px; display: block; margin-bottom: 24px; opacity: 0.6; }
.empty-state h3 { margin-bottom: 8px; }
.empty-state p { color: var(--color-text-secondary); margin-bottom: 28px; }
.empty-state .btn-primary { border: none; cursor: pointer; }
@media (max-width: 1024px) { .course-grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 640px) { .course-grid { grid-template-columns: 1fr; } }
</style>
