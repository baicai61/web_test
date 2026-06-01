<template>
  <div class="detail-page">
    <div v-if="course" class="page-container">
      <div class="player-section">
        <div class="player-frame">
          <video
            ref="videoRef"
            :key="playUrl"
            :src="playUrl"
            controls
            class="player"
            @timeupdate="onTimeUpdate"
            @loadedmetadata="onLoaded"
            @ended="onEnded"
          />
          <div v-if="trialEnded && !isPurchased" class="trial-overlay">
            <div class="trial-modal">
              <span class="trial-icon">🔒</span>
              <h3>试看已结束</h3>
              <p>购买课程后可观看全部内容，永久回看</p>
              <button class="btn-primary" @click="handleBuy">立即购买 ¥{{ course.price }}</button>
            </div>
          </div>
        </div>
        <div class="player-toolbar">
          <div class="player-meta">
            <span v-if="isPurchased" class="purchased-tag">已购 · 全部课时</span>
            <span v-else class="trial-tag">免费试看 {{ Math.floor(course.trial_seconds / 60) }} 分钟</span>
            <span class="divider">·</span>
            <span>{{ currentVideoTitle || '正在播放' }}</span>
          </div>
          <div class="speed-control">
            <label>倍速</label>
            <select v-model.number="playbackRate" @change="applySpeed">
              <option v-for="s in speeds" :key="s" :value="s">{{ s }}x</option>
            </select>
          </div>
        </div>
      </div>

      <div class="detail-body">
        <div class="main-col">
          <h1 class="course-title">{{ course.title }}</h1>
          <p class="course-sub">{{ course.subtitle }}</p>
          <div class="course-desc">
            <h3>课程介绍</h3>
            <p>{{ course.description || '本课程由资深名师团队精心打造，覆盖核心考点，配套习题与模拟演练，助力高效备考。' }}</p>
          </div>

          <div class="chapters">
            <h3>课程目录</h3>
            <p v-if="!course.chapters?.length" class="catalog-empty">
              该课程目录正在更新中，请先观看上方视频；若已购课仍无内容，请重启后端后刷新页面。
            </p>
            <template v-else>
            <div class="chapter-list">
              <div v-for="(ch, ci) in course.chapters" :key="ch.id" class="chapter">
                <div class="chapter-head">
                  <span class="chapter-num">{{ String(ci + 1).padStart(2, '0') }}</span>
                  <span class="chapter-title">{{ ch.title }}</span>
                </div>
                <div
                  v-for="v in ch.videos"
                  :key="v.id"
                  class="video-row"
                  :class="{ active: currentVideoId === v.id, done: completedVideos.has(v.id) }"
                  @click="switchVideo(v.id)"
                >
                  <span class="play-icon">{{ currentVideoId === v.id ? '▶' : completedVideos.has(v.id) ? '✓' : '○' }}</span>
                  <span class="video-name">{{ v.title }}</span>
                  <span class="video-dur">{{ formatDuration(v.duration_seconds) }}</span>
                </div>
              </div>
            </div>
            </template>
          </div>
        </div>

        <aside class="sidebar">
          <div class="purchase-card">
            <div class="price-row">
              <span class="price-current">¥{{ course.price }}</span>
              <span v-if="course.original_price" class="price-original">¥{{ course.original_price }}</span>
            </div>
            <p v-if="course.original_price" class="save-tip">
              立省 ¥{{ (Number(course.original_price) - Number(course.price)).toFixed(0) }}
            </p>
            <button v-if="!isPurchased" class="btn-primary buy-btn" @click="handleBuy">立即购买</button>
            <button v-else class="btn-primary buy-btn" disabled>已购买</button>
            <button class="btn-secondary action-btn" @click="handleAddCart">加入购物车</button>
            <button class="btn-secondary action-btn" @click="handleFavorite">♡ 收藏课程</button>
            <router-link to="/practice" class="btn-secondary action-btn link-btn">📝 配套刷题</router-link>
            <ul class="benefits">
              <li>✓ 永久回看，不限次数</li>
              <li>✓ 断点续播，多端同步</li>
              <li>✓ 配套刷题与模考</li>
            </ul>
          </div>
        </aside>
      </div>
    </div>
    <div v-else class="loading-wrap page-container">
      <el-skeleton :rows="8" animated />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { courseApi, learningApi, orderApi, tradeApi, type Course } from '@/api/course'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const course = ref<Course | null>(null)
const playUrl = ref('')
const trialEnded = ref(false)
const isPurchased = ref(false)
const currentVideoId = ref<number | null>(null)
const videoRef = ref<HTMLVideoElement>()
const playbackRate = ref(1)
const speeds = [0.75, 1, 1.25, 1.5, 2]
const completedVideos = ref<Set<number>>(new Set())
let saveTimer: ReturnType<typeof setTimeout> | null = null

const currentVideoTitle = computed(() => {
  if (!course.value?.chapters || !currentVideoId.value) return ''
  for (const ch of course.value.chapters) {
    const v = ch.videos.find((x) => x.id === currentVideoId.value)
    if (v) return v.title
  }
  return ''
})

function formatDuration(sec: number) {
  const m = Math.floor(sec / 60)
  const s = sec % 60
  return `${m}:${String(s).padStart(2, '0')}`
}

function firstVideoId(): number | null {
  const ch = course.value?.chapters?.[0]
  return ch?.videos?.[0]?.id ?? null
}

async function switchVideo(videoId: number) {
  currentVideoId.value = videoId
  trialEnded.value = false
  const playType = isPurchased.value ? 'full' : 'trial'
  const play = await courseApi.playUrl(Number(route.params.id), playType, videoId)
  isPurchased.value = play.purchased ?? isPurchased.value
  playUrl.value = play.url
  const resume = play.resumeSeconds ?? play.resume_seconds ?? 0
  setTimeout(() => {
    if (videoRef.value && resume > 0) {
      videoRef.value.currentTime = resume
    }
    applySpeed()
  }, 300)
}

onMounted(async () => {
  const id = Number(route.params.id)
  course.value = await courseApi.detail(id)
  const vid = firstVideoId()
  if (vid) await switchVideo(vid)
  if (userStore.token) {
    try {
      const prog = await learningApi.courseProgress(id)
      completedVideos.value = new Set(
        Object.entries(prog.videos || {})
          .filter(([, v]) => v.completed)
          .map(([k]) => Number(k)),
      )
    } catch {
      /* ignore */
    }
  }
})

function applySpeed() {
  if (videoRef.value) videoRef.value.playbackRate = playbackRate.value
}

function onLoaded() {
  applySpeed()
}

function onTimeUpdate() {
  if (!course.value || !videoRef.value) return
  if (!isPurchased.value && videoRef.value.currentTime >= course.value.trial_seconds) {
    videoRef.value.pause()
    trialEnded.value = true
  }
  scheduleSaveProgress()
}

function scheduleSaveProgress() {
  if (!userStore.token || !currentVideoId.value || !videoRef.value) return
  if (saveTimer) clearTimeout(saveTimer)
  saveTimer = setTimeout(() => {
    learningApi.saveProgress({
      video_id: currentVideoId.value!,
      course_id: course.value!.id,
      progress_seconds: Math.floor(videoRef.value!.currentTime),
      duration_seconds: Math.floor(videoRef.value!.duration || 0),
    }).catch(() => {})
  }, 3000)
}

function onEnded() {
  if (currentVideoId.value) completedVideos.value.add(currentVideoId.value)
  scheduleSaveProgress()
}

function requireLogin(): boolean {
  if (!userStore.token) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return false
  }
  return true
}

async function handleAddCart() {
  if (!requireLogin()) return
  await tradeApi.addCart(course.value!.id)
  ElMessage.success('已加入购物车')
}

async function handleFavorite() {
  if (!requireLogin()) return
  await tradeApi.addFavorite(course.value!.id)
  ElMessage.success('已收藏')
}

async function handleBuy() {
  if (!requireLogin()) return
  const order = await orderApi.create([course.value!.id])
  const orderNo = order.order_no || order.orderNo!
  await orderApi.mockPay(orderNo)
  ElMessage.success('购买成功')
  isPurchased.value = true
  trialEnded.value = false
  if (currentVideoId.value) await switchVideo(currentVideoId.value)
}
</script>

<style scoped>
.detail-page {
  background: var(--color-surface);
  padding-bottom: 64px;
}

.player-section {
  background: var(--color-ink);
  margin: 0 -32px;
  padding: 0 32px 24px;
}
.player-frame {
  position: relative;
  max-width: var(--content-max);
  margin: 0 auto;
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: 0 24px 48px rgba(0,0,0,0.4);
}
.player {
  width: 100%;
  max-height: 540px;
  display: block;
  background: #000;
}

.trial-overlay {
  position: absolute;
  inset: 0;
  background: rgba(10, 15, 26, 0.88);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
}
.trial-modal { text-align: center; padding: 40px; }
.trial-icon { font-size: 48px; display: block; margin-bottom: 16px; }
.trial-modal h3 { font-size: 24px; color: #fff; margin-bottom: 8px; }
.trial-modal p { color: rgba(255,255,255,0.6); margin-bottom: 24px; }

.player-toolbar {
  max-width: var(--content-max);
  margin: 16px auto 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}
.player-meta { font-size: 13px; color: rgba(255,255,255,0.5); }
.trial-tag, .purchased-tag { color: var(--color-gold); font-weight: 600; }
.divider { margin: 0 12px; }

.speed-control {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: rgba(255,255,255,0.7);
}
.speed-control select {
  padding: 4px 10px;
  border-radius: var(--radius-md);
  border: 1px solid rgba(255,255,255,0.2);
  background: rgba(255,255,255,0.1);
  color: #fff;
}

.detail-body {
  display: grid;
  grid-template-columns: 1fr 340px;
  gap: 48px;
  margin-top: 40px;
  align-items: start;
}

.course-title { font-size: 32px; line-height: 1.3; margin-bottom: 8px; }
.course-sub { font-size: 16px; color: var(--color-text-secondary); margin-bottom: 32px; }

.course-desc, .chapters {
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: 28px 32px;
  margin-bottom: 24px;
}
.course-desc h3, .chapters h3 {
  font-size: 18px;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--color-border);
}
.catalog-empty {
  font-size: 14px;
  color: var(--color-text-secondary);
  line-height: 1.7;
  padding: 16px 0;
}
.course-desc p { font-size: 15px; color: var(--color-text-secondary); line-height: 1.8; }

.chapter { margin-bottom: 20px; }
.chapter-head {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}
.chapter-num {
  font-family: var(--font-display);
  font-size: 14px;
  color: var(--color-gold-dark);
  font-weight: 700;
}
.chapter-title { font-weight: 600; font-size: 15px; }

.video-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  margin-left: 32px;
  border-radius: var(--radius-md);
  transition: var(--transition);
  cursor: pointer;
}
.video-row:hover { background: rgba(201, 168, 76, 0.06); }
.video-row.active {
  background: rgba(201, 168, 76, 0.12);
  border-left: 3px solid var(--color-gold);
  margin-left: 29px;
}
.video-row.done .video-name { color: var(--color-text-muted); }
.play-icon {
  width: 28px;
  height: 28px;
  background: var(--color-surface);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 10px;
  color: var(--color-gold-dark);
}
.video-name { flex: 1; font-size: 14px; color: var(--color-text-secondary); }
.video-dur { font-size: 13px; color: var(--color-text-muted); }

.sidebar { position: sticky; top: calc(var(--header-height) + 24px); }

.purchase-card {
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  padding: 32px;
  box-shadow: var(--shadow-md);
}
.price-row { margin-bottom: 4px; }
.price-row .price-current { font-size: 36px; }
.save-tip {
  font-size: 13px;
  color: var(--color-crimson);
  font-weight: 600;
  margin-bottom: 24px;
}
.buy-btn {
  width: 100%;
  padding: 16px;
  margin-bottom: 12px;
  border: none;
  cursor: pointer;
  font-size: 16px;
}
.buy-btn:disabled { opacity: 0.6; cursor: not-allowed; }
.action-btn { width: 100%; margin-bottom: 10px; display: block; text-align: center; text-decoration: none; }
.link-btn { box-sizing: border-box; }
.benefits {
  list-style: none;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid var(--color-border);
}
.benefits li {
  font-size: 13px;
  color: var(--color-text-secondary);
  margin-bottom: 10px;
}

.loading-wrap { padding: 48px 0; }

@media (max-width: 960px) {
  .detail-body { grid-template-columns: 1fr; }
  .sidebar { position: static; }
}
</style>
