<template>
  <div class="courses-page page-section">
    <div class="page-container">
      <div class="page-header">
        <div>
          <span class="eyebrow">All Courses</span>
          <h1>全部课程</h1>
          <p>系统化课程体系，覆盖公考全科目</p>
        </div>
        <div class="search-bar">
          <el-input
            v-model="keyword"
            placeholder="搜索课程名称..."
            size="large"
            clearable
            @keyup.enter="load"
            @clear="load"
          >
            <template #prefix>
              <span class="search-icon">🔍</span>
            </template>
          </el-input>
          <button class="btn-primary" @click="load">搜索</button>
        </div>
      </div>

      <div class="filter-chips">
        <button
          v-for="f in filters"
          :key="f"
          class="chip"
          :class="{ active: activeFilter === f }"
          @click="activeFilter = f; load()"
        >
          {{ f }}
        </button>
      </div>

      <div v-if="courses.length" class="course-grid">
        <CourseCard
          v-for="course in courses"
          :key="course.id"
          :course="course"
          @click="$router.push(`/courses/${course.id}`)"
        />
      </div>
      <div v-else class="empty-wrap">
        <el-empty description="暂无匹配课程">
          <button class="btn-secondary" @click="keyword = ''; load()">清除筛选</button>
        </el-empty>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { courseApi, type Course } from '@/api/course'

const route = useRoute()
import CourseCard from '@/components/course/CourseCard.vue'

const courses = ref<Course[]>([])
const keyword = ref('')
const filters = ['全部', '行测', '申论', '面试', '公基']
const activeFilter = ref('全部')

async function load() {
  const data = await courseApi.list({
    keyword: keyword.value || undefined,
    category: activeFilter.value !== '全部' ? activeFilter.value : undefined,
  })
  courses.value = data.items
}

onMounted(() => {
  if (route.query.category) activeFilter.value = String(route.query.category)
  load()
})
</script>

<style scoped>
.courses-page { background: var(--color-surface); min-height: 60vh; }

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 32px;
  margin-bottom: 32px;
  flex-wrap: wrap;
}
.eyebrow {
  display: block;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.15em;
  color: var(--color-gold-dark);
  margin-bottom: 8px;
}
.page-header h1 {
  font-size: 36px;
  margin-bottom: 8px;
}
.page-header p {
  font-size: 15px;
  color: var(--color-text-secondary);
}

.search-bar {
  display: flex;
  gap: 12px;
  min-width: 360px;
}
.search-bar :deep(.el-input) { flex: 1; }
.search-icon { font-size: 16px; opacity: 0.5; }

.filter-chips {
  display: flex;
  gap: 10px;
  margin-bottom: 36px;
  flex-wrap: wrap;
}
.chip {
  padding: 8px 20px;
  background: var(--color-surface-elevated);
  border: 1.5px solid var(--color-border);
  border-radius: var(--radius-full);
  font-size: 14px;
  font-weight: 500;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: var(--transition);
}
.chip:hover { border-color: var(--color-gold); color: var(--color-gold-dark); }
.chip.active {
  background: var(--color-ink);
  border-color: var(--color-ink);
  color: #fff;
}

.course-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 28px;
}

.empty-wrap { padding: 64px 0; }

@media (max-width: 1024px) {
  .course-grid { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 640px) {
  .course-grid { grid-template-columns: 1fr; }
  .search-bar { min-width: 100%; flex-direction: column; }
}
</style>
