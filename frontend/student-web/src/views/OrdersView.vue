<template>
  <div class="orders-page page-section">
    <div class="page-container">
      <SectionTitle eyebrow="Orders" title="我的订单" subtitle="查看购课记录与支付状态" />

      <div v-if="orders.length" class="orders-list">
        <div v-for="order in orders" :key="order.orderNo" class="order-card">
          <div class="order-header">
            <span class="order-no">{{ order.orderNo }}</span>
            <span class="order-status" :class="order.status">{{ statusText(order.status) }}</span>
          </div>
          <div class="order-body">
            <div class="order-amount">
              <span class="label">实付金额</span>
              <span class="price-current">¥{{ order.payAmount }}</span>
            </div>
            <span class="order-time">{{ order.createdAt }}</span>
          </div>
        </div>
      </div>

      <div v-else class="empty-state">
        <span class="empty-icon">📋</span>
        <h3>暂无订单</h3>
        <p>购课记录将显示在这里</p>
        <button class="btn-primary" @click="$router.push('/courses')">去购课</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { orderApi } from '@/api/course'
import SectionTitle from '@/components/common/SectionTitle.vue'

const orders = ref<Array<{ orderNo: string; payAmount: number; status: string; createdAt: string }>>([])

const STATUS_MAP: Record<string, string> = {
  PENDING: '待支付',
  PAID: '已支付',
  COMPLETED: '已完成',
  CLOSED: '已关闭',
  REFUNDED: '已退款',
}

function statusText(s: string) { return STATUS_MAP[s] || s }

onMounted(async () => {
  const data = await orderApi.list()
  orders.value = data.items
})
</script>

<style scoped>
.orders-page { background: var(--color-surface); min-height: 60vh; }

.orders-list { display: flex; flex-direction: column; gap: 16px; }

.order-card {
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  overflow: hidden;
  transition: var(--transition);
}
.order-card:hover { box-shadow: var(--shadow-md); }

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background: var(--color-surface);
  border-bottom: 1px solid var(--color-border);
}
.order-no {
  font-family: monospace;
  font-size: 13px;
  color: var(--color-text-secondary);
}
.order-status {
  padding: 4px 14px;
  border-radius: var(--radius-full);
  font-size: 12px;
  font-weight: 600;
}
.order-status.PENDING { background: #fef3c7; color: #b45309; }
.order-status.PAID { background: #d1fae5; color: #047857; }
.order-status.CLOSED { background: #f1f5f9; color: #64748b; }

.order-body {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
}
.order-amount .label {
  display: block;
  font-size: 12px;
  color: var(--color-text-muted);
  margin-bottom: 4px;
}
.order-time {
  font-size: 13px;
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
</style>
