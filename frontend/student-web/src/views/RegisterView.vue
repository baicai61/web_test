<template>
  <div class="register-page">
    <div class="form-card page-container">
      <h2>创建账号</h2>
      <p class="form-sub">注册后即可购课、刷题、同步学习进度</p>
      <el-form :model="form" @submit.prevent="handleRegister" class="form">
        <el-form-item>
          <label>用户名</label>
          <el-input v-model="form.username" placeholder="3-20 位字符" size="large" />
        </el-form-item>
        <el-form-item>
          <label>手机号（选填）</label>
          <el-input v-model="form.phone" placeholder="用于找回账号" size="large" />
        </el-form-item>
        <el-form-item>
          <label>密码</label>
          <el-input v-model="form.password" type="password" show-password size="large" />
        </el-form-item>
        <button type="submit" class="btn-primary submit-btn" :disabled="loading">
          {{ loading ? '注册中...' : '注 册' }}
        </button>
      </el-form>
      <p class="switch-link">
        已有账号？<router-link to="/login">去登录</router-link>
      </p>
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
const form = reactive({ username: '', password: '', phone: '' })

async function handleRegister() {
  if (!form.username || !form.password) {
    ElMessage.warning('请填写用户名和密码')
    return
  }
  loading.value = true
  try {
    await userStore.register(form.username, form.password, form.phone || undefined)
    ElMessage.success('注册成功')
    router.push('/')
  } catch (e: any) {
    ElMessage.error(e.message || '注册失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-surface);
  padding: 40px 20px;
}
.form-card {
  max-width: 440px;
  width: 100%;
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  padding: 40px 36px;
  box-shadow: var(--shadow-lg);
}
.form-card h2 { font-size: 28px; margin-bottom: 8px; }
.form-sub { color: var(--color-text-secondary); margin-bottom: 28px; }
.form label { display: block; font-size: 13px; font-weight: 600; margin-bottom: 8px; }
.submit-btn { width: 100%; padding: 14px; border: none; cursor: pointer; margin-top: 8px; }
.switch-link { text-align: center; margin-top: 20px; font-size: 14px; color: var(--color-text-secondary); }
.switch-link a { color: var(--color-gold-dark); font-weight: 600; }
</style>
