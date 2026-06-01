<template>
  <article class="course-card" @click="$emit('click')">
    <div class="cover-wrap">
      <img :src="course.cover_url || fallbackCover" :alt="course.title" class="cover" loading="lazy" />
      <div class="cover-overlay" />
      <span v-if="course.trial_seconds" class="trial-badge">试看 {{ Math.floor(course.trial_seconds / 60) }} 分钟</span>
    </div>
    <div class="body">
      <h3 class="title">{{ course.title }}</h3>
      <p v-if="course.subtitle" class="subtitle">{{ course.subtitle }}</p>
      <div class="footer">
        <div class="price">
          <span class="price-current">¥{{ course.price }}</span>
          <span v-if="course.original_price" class="price-original">¥{{ course.original_price }}</span>
        </div>
        <span class="cta">查看详情 →</span>
      </div>
    </div>
  </article>
</template>

<script setup lang="ts">
import type { Course } from '@/api/course'

defineProps<{ course: Course }>()
defineEmits<{ click: [] }>()

const fallbackCover = 'https://images.unsplash.com/photo-1434030216411-0b793f4b4173?w=600&h=340&fit=crop'
</script>

<style scoped>
.course-card {
  background: var(--color-surface-elevated);
  border-radius: var(--radius-lg);
  overflow: hidden;
  border: 1px solid var(--color-border);
  cursor: pointer;
  transition: var(--transition);
}
.course-card:hover {
  transform: translateY(-6px);
  box-shadow: var(--shadow-lg);
  border-color: rgba(201, 168, 76, 0.3);
}
.course-card:hover .cover { transform: scale(1.05); }
.course-card:hover .cta { color: var(--color-gold-dark); }

.cover-wrap {
  position: relative;
  aspect-ratio: 16 / 9;
  overflow: hidden;
  background: var(--color-ink-muted);
}
.cover {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}
.cover-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, rgba(10,15,26,0.5) 0%, transparent 50%);
  pointer-events: none;
}
.trial-badge {
  position: absolute;
  top: 12px;
  left: 12px;
  padding: 4px 12px;
  background: rgba(201, 168, 76, 0.95);
  color: var(--color-ink);
  font-size: 12px;
  font-weight: 600;
  border-radius: var(--radius-full);
}

.body { padding: 20px 22px 22px; }
.title {
  font-size: 17px;
  line-height: 1.4;
  color: var(--color-text);
  margin-bottom: 6px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.subtitle {
  font-size: 13px;
  color: var(--color-text-muted);
  margin-bottom: 16px;
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.cta {
  font-size: 13px;
  font-weight: 600;
  color: var(--color-text-muted);
  transition: var(--transition);
}
</style>
