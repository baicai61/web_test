<template>
  <div class="home">
    <!-- Hero -->
    <section class="hero">
      <div class="hero-bg">
        <div class="mesh mesh-1" />
        <div class="mesh mesh-2" />
        <div class="grid-pattern" />
      </div>
      <div class="hero-inner page-container">
        <div class="hero-content">
          <span class="hero-badge">2026 国考 / 省考系统班</span>
          <h1 class="hero-title">
            墨韵金章<br />
            <em>精品公考之路</em>
          </h1>
          <p class="hero-desc">
            名师体系化课程 · 智能试看体验 · 一站式购课学习<br />
            从零基础到成功上岸，每一步都经过精心设计
          </p>
          <div class="hero-actions">
            <button class="btn-primary" @click="$router.push('/courses')">探索全部课程</button>
            <button class="btn-ghost" @click="$router.push('/practice')">免费刷题</button>
            <button class="btn-ghost" @click="$router.push('/courses/1')">免费试看</button>
          </div>
          <div class="hero-stats">
            <div v-for="s in stats" :key="s.label" class="stat">
              <span class="stat-value">{{ s.value }}</span>
              <span class="stat-label">{{ s.label }}</span>
            </div>
          </div>
        </div>
        <div class="hero-visual">
          <div class="visual-card">
            <img src="https://images.unsplash.com/photo-1523240795612-9a054b0db644?w=600&h=400&fit=crop" alt="" />
            <div class="visual-badge">
              <span class="badge-num">98%</span>
              <span class="badge-text">学员满意度</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 学习数据（登录后） -->
    <section v-if="studySummary" class="study-dash page-container">
      <div class="dash-card">
        <h3>今日学习</h3>
        <div class="dash-stats">
          <div><span class="n">{{ studySummary.studyMinutes }}</span><span class="l">分钟</span></div>
          <div><span class="n">{{ studySummary.completedVideos }}</span><span class="l">完成课时</span></div>
          <div><span class="n">{{ studySummary.purchasedCourses }}</span><span class="l">在学课程</span></div>
        </div>
        <button class="btn-secondary" @click="$router.push('/my-courses')">继续学习 →</button>
      </div>
      <div class="dash-card practice-promo" @click="$router.push('/practice')">
        <span class="promo-icon">📝</span>
        <h3>智能刷题</h3>
        <p>软件测试 365 题 · 15 模块专项，即时解析</p>
        <span class="promo-cta">开始练习 →</span>
      </div>
    </section>

    <!-- Banner 轮播 -->
    <section v-if="banners.length" class="banner-section page-container">
      <el-carousel height="320px" :interval="5000" arrow="hover">
        <el-carousel-item v-for="b in banners" :key="b.id">
          <div class="banner-slide" @click="goLink(b.linkUrl)">
            <img :src="b.imageUrl" :alt="b.title" />
            <div class="banner-content">
              <span class="banner-tag">限时推荐</span>
              <h3>{{ b.title }}</h3>
              <span class="banner-cta">立即了解 →</span>
            </div>
          </div>
        </el-carousel-item>
      </el-carousel>
    </section>

    <!-- 分类 -->
    <section class="page-section categories-section">
      <div class="page-container">
        <SectionTitle eyebrow="Categories" title="精选方向" subtitle="覆盖公考全科目，系统化备考路径" />
        <div class="categories">
          <div
            v-for="(cat, i) in categories"
            :key="cat.id"
            class="category-card"
            :style="{ '--delay': `${i * 0.08}s` }"
            @click="$router.push(`/courses?category=${encodeURIComponent(cat.name)}`)"
          >
            <span class="cat-icon">{{ cat.icon }}</span>
            <span class="cat-name">{{ cat.name }}</span>
            <span class="cat-arrow">→</span>
          </div>
        </div>
      </div>
    </section>

    <!-- 推荐课程 -->
    <section class="page-section courses-section">
      <div class="page-container">
        <SectionTitle eyebrow="Featured" title="推荐课程" subtitle="名师团队打造，助力高效备考">
          <template #action>
            <button class="btn-secondary" @click="$router.push('/courses')">查看全部</button>
          </template>
        </SectionTitle>
        <div class="course-grid">
          <CourseCard
            v-for="course in courses"
            :key="course.id"
            :course="course"
            @click="$router.push(`/courses/${course.id}`)"
          />
        </div>
      </div>
    </section>

    <!-- 信任背书 -->
    <section class="trust-section">
      <div class="page-container trust-grid">
        <div v-for="t in trustItems" :key="t.title" class="trust-item">
          <span class="trust-icon">{{ t.icon }}</span>
          <h4>{{ t.title }}</h4>
          <p>{{ t.desc }}</p>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { contentApi, learningApi, type Banner, type Category, type Course } from '@/api/course'
import CourseCard from '@/components/course/CourseCard.vue'
import SectionTitle from '@/components/common/SectionTitle.vue'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()
const banners = ref<Banner[]>([])
const categories = ref<Category[]>([])
const courses = ref<Course[]>([])
const studySummary = ref<{ studyMinutes: number; completedVideos: number; purchasedCourses: number } | null>(null)

const stats = [
  { value: '12万+', label: '注册学员' },
  { value: '860+', label: '精品课时' },
  { value: '96%', label: '好评率' },
]

const trustItems = [
  { icon: '🎯', title: '精准考点', desc: '紧贴最新考纲，覆盖高频考点' },
  { icon: '👨‍🏫', title: '名师团队', desc: '10年+教龄资深讲师亲授' },
  { icon: '📱', title: '随时学习', desc: '支持多端同步，断点续播' },
  { icon: '🔒', title: '购课保障', desc: '7天无理由退款，安心备考' },
]

function goLink(link: string) {
  if (link.startsWith('/')) router.push(link)
}

onMounted(async () => {
  const data = await contentApi.home()
  banners.value = data.banners
  categories.value = data.categories
  courses.value = data.recommendedCourses
  if (userStore.token) {
    try {
      studySummary.value = await learningApi.summary()
    } catch {
      /* ignore */
    }
  }
})
</script>

<style scoped>
/* Hero */
.hero {
  position: relative;
  min-height: 620px;
  display: flex;
  align-items: center;
  overflow: hidden;
  background: var(--color-ink);
}
.hero-bg { position: absolute; inset: 0; }
.mesh {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.4;
}
.mesh-1 {
  width: 600px; height: 600px;
  background: radial-gradient(circle, var(--color-gold) 0%, transparent 70%);
  top: -200px; right: -100px;
}
.mesh-2 {
  width: 400px; height: 400px;
  background: radial-gradient(circle, #3b5998 0%, transparent 70%);
  bottom: -100px; left: -100px;
  opacity: 0.25;
}
.grid-pattern {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px);
  background-size: 48px 48px;
}

.hero-inner {
  position: relative;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 64px;
  align-items: center;
  padding-top: 48px;
  padding-bottom: 80px;
}

.hero-badge {
  display: inline-block;
  padding: 6px 16px;
  background: rgba(201, 168, 76, 0.15);
  border: 1px solid rgba(201, 168, 76, 0.35);
  color: var(--color-gold-light);
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 0.05em;
  border-radius: var(--radius-full);
  margin-bottom: 24px;
}

.hero-title {
  font-size: clamp(36px, 5vw, 52px);
  color: #fff;
  line-height: 1.2;
  margin-bottom: 20px;
}
.hero-title em {
  font-style: normal;
  background: linear-gradient(135deg, var(--color-gold-light) 0%, var(--color-gold) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero-desc {
  font-size: 16px;
  color: rgba(255,255,255,0.65);
  line-height: 1.8;
  margin-bottom: 36px;
}

.hero-actions {
  display: flex;
  gap: 16px;
  margin-bottom: 48px;
}

.hero-stats {
  display: flex;
  gap: 48px;
  padding-top: 32px;
  border-top: 1px solid rgba(255,255,255,0.1);
}
.stat-value {
  display: block;
  font-family: var(--font-display);
  font-size: 28px;
  font-weight: 700;
  color: var(--color-gold);
  line-height: 1.2;
}
.stat-label {
  font-size: 13px;
  color: rgba(255,255,255,0.5);
}

.hero-visual { display: flex; justify-content: center; }
.visual-card {
  position: relative;
  border-radius: var(--radius-xl);
  overflow: hidden;
  box-shadow: 0 32px 64px rgba(0,0,0,0.4);
  border: 1px solid rgba(201, 168, 76, 0.2);
}
.visual-card img {
  width: 100%;
  max-width: 480px;
  aspect-ratio: 4/3;
  object-fit: cover;
}
.visual-badge {
  position: absolute;
  bottom: 24px;
  right: 24px;
  background: rgba(10, 15, 26, 0.85);
  backdrop-filter: blur(12px);
  padding: 16px 24px;
  border-radius: var(--radius-md);
  border: 1px solid rgba(201, 168, 76, 0.3);
  text-align: center;
}
.badge-num {
  display: block;
  font-family: var(--font-display);
  font-size: 32px;
  font-weight: 700;
  color: var(--color-gold);
}
.badge-text { font-size: 12px; color: rgba(255,255,255,0.7); }

/* Study dashboard */
.study-dash {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
  margin-top: -32px;
  position: relative;
  z-index: 2;
}
.dash-card {
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  padding: 28px 32px;
  box-shadow: var(--shadow-md);
}
.dash-card h3 { font-size: 18px; margin-bottom: 20px; }
.dash-stats {
  display: flex;
  gap: 32px;
  margin-bottom: 20px;
}
.dash-stats .n {
  display: block;
  font-family: var(--font-display);
  font-size: 28px;
  font-weight: 700;
  color: var(--color-gold-dark);
}
.dash-stats .l { font-size: 12px; color: var(--color-text-muted); }
.practice-promo { cursor: pointer; transition: var(--transition); background: var(--color-ink); color: #fff; border-color: transparent; }
.practice-promo:hover { transform: translateY(-2px); box-shadow: var(--shadow-lg); }
.promo-icon { font-size: 36px; display: block; margin-bottom: 12px; }
.practice-promo p { color: rgba(255,255,255,0.65); font-size: 14px; margin-bottom: 16px; }
.promo-cta { color: var(--color-gold-light); font-weight: 600; font-size: 14px; }

/* Banner */
.banner-section { margin-top: 24px; position: relative; z-index: 2; }
.banner-slide {
  position: relative;
  height: 320px;
  border-radius: var(--radius-xl);
  overflow: hidden;
  cursor: pointer;
}
.banner-slide img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.6s ease;
}
.banner-slide:hover img { transform: scale(1.03); }
.banner-content {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  padding: 40px 48px;
  background: linear-gradient(to top, rgba(10,15,26,0.85) 0%, transparent 60%);
}
.banner-tag {
  display: inline-block;
  width: fit-content;
  padding: 4px 12px;
  background: var(--color-gold);
  color: var(--color-ink);
  font-size: 12px;
  font-weight: 700;
  border-radius: var(--radius-full);
  margin-bottom: 12px;
}
.banner-content h3 {
  font-size: 28px;
  color: #fff;
  margin-bottom: 8px;
}
.banner-cta {
  font-size: 14px;
  font-weight: 600;
  color: var(--color-gold-light);
}

/* Categories */
.categories-section { background: var(--color-surface-elevated); }
.categories {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}
.category-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 24px 28px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  cursor: pointer;
  transition: var(--transition);
  animation: fadeUp 0.5s ease backwards;
  animation-delay: var(--delay);
}
.category-card:hover {
  border-color: rgba(201, 168, 76, 0.4);
  box-shadow: var(--shadow-md);
  transform: translateY(-3px);
}
.cat-icon { font-size: 32px; }
.cat-name {
  flex: 1;
  font-size: 16px;
  font-weight: 600;
  color: var(--color-text);
}
.cat-arrow {
  color: var(--color-text-muted);
  transition: var(--transition);
}
.category-card:hover .cat-arrow {
  color: var(--color-gold-dark);
  transform: translateX(4px);
}

/* Courses */
.courses-section { background: var(--color-surface); }
.course-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 28px;
}

/* Trust */
.trust-section {
  background: var(--color-ink-soft);
  padding: 64px 0;
}
.trust-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 32px;
}
.trust-item {
  text-align: center;
  padding: 24px 16px;
}
.trust-icon { font-size: 36px; display: block; margin-bottom: 16px; }
.trust-item h4 {
  font-size: 16px;
  color: #fff;
  margin-bottom: 8px;
}
.trust-item p {
  font-size: 13px;
  color: rgba(255,255,255,0.55);
  line-height: 1.6;
}

@keyframes fadeUp {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}

:deep(.el-carousel__indicators) { bottom: 16px; }
:deep(.el-carousel__button) { width: 24px; height: 4px; border-radius: 2px; }

@media (max-width: 1024px) {
  .hero-inner { grid-template-columns: 1fr; text-align: center; }
  .hero-visual { display: none; }
  .hero-actions, .hero-stats { justify-content: center; }
  .course-grid { grid-template-columns: repeat(2, 1fr); }
  .categories { grid-template-columns: repeat(2, 1fr); }
  .trust-grid { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 640px) {
  .course-grid, .categories, .trust-grid, .study-dash { grid-template-columns: 1fr; }
  .hero-stats { flex-direction: column; gap: 24px; align-items: center; }
}
</style>
