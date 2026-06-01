<template>
  <div class="cart-page page-section">
    <div class="page-container">
      <SectionTitle eyebrow="Cart" title="购物车" subtitle="确认课程后一键结算" />

      <div v-if="items.length" class="cart-layout">
        <div class="cart-items">
          <div v-for="item in items" :key="item.courseId" class="cart-item">
            <div class="item-icon">📚</div>
            <div class="item-info">
              <h4>{{ item.title }}</h4>
              <span class="item-price">¥{{ item.price }}</span>
            </div>
            <button class="btn-remove" @click="removeItem(item.courseId)">删除</button>
            <button class="btn-primary checkout-btn" @click="checkout([item.courseId])">结算</button>
          </div>
        </div>
        <div class="cart-summary">
          <h3>订单摘要</h3>
          <div class="summary-row">
            <span>商品数量</span>
            <span>{{ items.length }} 件</span>
          </div>
          <div class="summary-row total">
            <span>合计</span>
            <span class="price-current">¥{{ totalPrice }}</span>
          </div>
          <button class="btn-primary checkout-all" @click="checkoutAll">合并结算</button>
          <p class="summary-note">支持 Mock 支付，购课即开通学习权限</p>
        </div>
      </div>

      <div v-else class="empty-state">
        <span class="empty-icon">🛒</span>
        <h3>购物车是空的</h3>
        <p>去发现适合你的备考课程吧</p>
        <button class="btn-primary" @click="$router.push('/courses')">浏览课程</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { orderApi, tradeApi } from '@/api/course'
import SectionTitle from '@/components/common/SectionTitle.vue'

const router = useRouter()
const items = ref<Array<{ courseId: number; title: string; price: number }>>([])

const totalPrice = computed(() =>
  items.value.reduce((sum, i) => sum + i.price, 0).toFixed(2),
)

async function load() {
  const data = await tradeApi.getCart()
  items.value = data.items
}

onMounted(load)

async function removeItem(courseId: number) {
  await tradeApi.removeCart(courseId)
  ElMessage.success('已移除')
  await load()
}

async function checkout(courseIds: number[]) {
  const order = await orderApi.create(courseIds)
  const orderNo = order.order_no || order.orderNo!
  await orderApi.mockPay(orderNo)
  ElMessage.success('支付成功')
  router.push('/my-courses')
}

function checkoutAll() {
  checkout(items.value.map((i) => i.courseId))
}
</script>

<style scoped>
.cart-page { background: var(--color-surface); min-height: 60vh; padding-bottom: 80px; }

.cart-layout {
  display: grid;
  grid-template-columns: 1fr 320px;
  gap: 32px;
  align-items: start;
}

.cart-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 24px 28px;
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.item-icon {
  width: 56px;
  height: 56px;
  background: rgba(201, 168, 76, 0.1);
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}
.item-info { flex: 1; min-width: 160px; }
.item-info h4 { font-size: 16px; margin-bottom: 4px; }
.item-price { font-size: 18px; font-weight: 700; color: var(--color-crimson); }

.btn-remove {
  padding: 8px 16px;
  background: transparent;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-full);
  font-size: 13px;
  cursor: pointer;
  color: var(--color-text-secondary);
}
.btn-remove:hover { border-color: var(--color-crimson); color: var(--color-crimson); }

.checkout-btn {
  padding: 10px 24px;
  border: none;
  cursor: pointer;
  font-size: 14px;
}

.cart-summary {
  position: sticky;
  top: calc(var(--header-height) + 24px);
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  padding: 28px;
}
.cart-summary h3 {
  font-size: 18px;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--color-border);
}
.summary-row {
  display: flex;
  justify-content: space-between;
  font-size: 14px;
  color: var(--color-text-secondary);
  margin-bottom: 12px;
}
.summary-row.total {
  font-size: 16px;
  font-weight: 600;
  color: var(--color-text);
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid var(--color-border);
}
.checkout-all {
  width: 100%;
  margin-top: 20px;
  padding: 14px;
  border: none;
  cursor: pointer;
  font-size: 15px;
}
.summary-note {
  margin-top: 16px;
  font-size: 12px;
  color: var(--color-text-muted);
}

.empty-state {
  text-align: center;
  padding: 80px 24px;
  background: var(--color-surface-elevated);
  border-radius: var(--radius-xl);
  border: 1px dashed var(--color-border-strong);
}
.empty-icon { font-size: 64px; display: block; margin-bottom: 24px; opacity: 0.6; }
.empty-state h3 { font-size: 22px; margin-bottom: 8px; }
.empty-state p { color: var(--color-text-secondary); margin-bottom: 28px; }
.empty-state .btn-primary { border: none; cursor: pointer; }

@media (max-width: 768px) {
  .cart-layout { grid-template-columns: 1fr; }
}
</style>
