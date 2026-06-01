<template>
  <div class="login-page">
    <div class="login-brand">
      <div class="brand-bg">
        <div class="orb orb-1" />
        <div class="orb orb-2" />
      </div>
      <div class="brand-content">
        <div class="brand-mark">公</div>
        <h1>考公学堂</h1>
        <p class="tagline">墨韵金章 · 精品公考之路</p>
        <ul class="features">
          <li><span>✦</span> 体系化名师课程</li>
          <li><span>✦</span> 免费试看 · 即学即练</li>
          <li><span>✦</span> 购课即开通 · 永久回看</li>
        </ul>
      </div>
    </div>

    <div class="login-form-wrap">
      <div class="form-card">
        <h2>欢迎回来</h2>
        <p class="form-sub">登录后开始你的备考之旅</p>

        <el-form :model="form" @submit.prevent="handleLogin" class="form">
          <el-form-item>
            <label>用户名</label>
            <el-input v-model="form.username" placeholder="demo" size="large" />
          </el-form-item>
          <el-form-item>
            <label>密码</label>
            <el-input v-model="form.password" type="password" placeholder="123456" show-password size="large" />
          </el-form-item>
          <button type="submit" class="btn-primary submit-btn" :disabled="loading">
            {{ loading ? '登录中...' : '登 录' }}
          </button>
        </el-form>

        <p class="switch-link">
          还没有账号？<router-link to="/register">立即注册</router-link>
        </p>
        <p class="demo-hint">演示账号：demo / 123456</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()
const loading = ref(false)
const form = reactive({ username: 'demo', password: '123456' })

async function handleLogin() {
  loading.value = true
  try {
    await userStore.login(form.username, form.password)
    ElMessage.success('登录成功，欢迎回来')
    router.push('/')
  } catch (e: any) {
    ElMessage.error(e.message || '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  display: grid;
  grid-template-columns: 1fr 1fr;
  min-height: 100vh;
}

.login-brand {
  position: relative;
  background: var(--color-ink);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}
.brand-bg { position: absolute; inset: 0; }
.orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(60px);
}
.orb-1 {
  width: 400px; height: 400px;
  background: rgba(201, 168, 76, 0.25);
  top: 20%; left: -10%;
}
.orb-2 {
  width: 300px; height: 300px;
  background: rgba(59, 89, 152, 0.2);
  bottom: 10%; right: -5%;
}

.brand-content {
  position: relative;
  padding: 48px;
  max-width: 420px;
}
.brand-mark {
  width: 64px;
  height: 64px;
  background: rgba(201, 168, 76, 0.15);
  border: 2px solid rgba(201, 168, 76, 0.4);
  color: var(--color-gold);
  font-family: var(--font-display);
  font-size: 32px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-lg);
  margin-bottom: 32px;
}
.brand-content h1 {
  font-size: 40px;
  color: #fff;
  margin-bottom: 12px;
}
.tagline {
  font-size: 16px;
  color: var(--color-gold-light);
  opacity: 0.85;
  margin-bottom: 40px;
}
.features {
  list-style: none;
}
.features li {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 15px;
  color: rgba(255,255,255,0.7);
  margin-bottom: 16px;
}
.features span { color: var(--color-gold); }

.login-form-wrap {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48px;
  background: var(--color-surface);
}

.form-card {
  width: 100%;
  max-width: 400px;
}
.form-card h2 {
  font-size: 32px;
  color: var(--color-text);
  margin-bottom: 8px;
}
.form-sub {
  font-size: 15px;
  color: var(--color-text-secondary);
  margin-bottom: 36px;
}

.form label {
  display: block;
  font-size: 13px;
  font-weight: 600;
  color: var(--color-text-secondary);
  margin-bottom: 8px;
}
.form :deep(.el-form-item) { margin-bottom: 24px; }

.submit-btn {
  width: 100%;
  margin-top: 8px;
  padding: 16px;
  font-size: 16px;
  border: none;
  cursor: pointer;
}
.submit-btn:disabled { opacity: 0.7; cursor: not-allowed; }

.switch-link {
  text-align: center;
  margin-top: 20px;
  font-size: 14px;
  color: var(--color-text-secondary);
}
.switch-link a { color: var(--color-gold-dark); font-weight: 600; }
.demo-hint {
  margin-top: 12px;
  text-align: center;
  font-size: 13px;
  color: var(--color-text-muted);
  padding: 12px;
  background: rgba(201, 168, 76, 0.08);
  border-radius: var(--radius-md);
}

@media (max-width: 768px) {
  .login-page { grid-template-columns: 1fr; }
  .login-brand { min-height: 280px; padding: 32px; }
  .features { display: none; }
}
</style>
