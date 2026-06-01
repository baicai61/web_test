<template>
  <footer class="footer">
    <div class="footer-inner page-container">
      <div class="footer-brand">
        <div class="brand-mark">公</div>
        <div>
          <div class="name">考公学堂</div>
          <div class="slogan">墨韵金章 · 助力上岸</div>
        </div>
      </div>
      <div class="footer-links">
        <div class="col">
          <h4>课程</h4>
          <router-link to="/courses">全部课程</router-link>
          <router-link to="/my-courses">我的学习</router-link>
        </div>
        <div class="col">
          <h4>服务</h4>
          <a href="#">帮助中心</a>
          <a href="#">联系客服</a>
        </div>
      </div>
      <div class="footer-copy">
        © 2026 考公学堂 · 精品公考在线教育平台
      </div>
    </div>
  </footer>
</template>

<style scoped>
.footer {
  background: var(--color-ink);
  color: rgba(255,255,255,0.7);
  padding: 56px 0 32px;
  margin-top: auto;
}
.footer-inner {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 48px;
}
.footer-brand {
  display: flex;
  gap: 16px;
  align-items: flex-start;
}
.brand-mark {
  width: 48px;
  height: 48px;
  background: rgba(201, 168, 76, 0.15);
  color: var(--color-gold);
  font-family: var(--font-display);
  font-size: 24px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-md);
  border: 1px solid rgba(201, 168, 76, 0.3);
}
.name {
  font-family: var(--font-display);
  font-size: 20px;
  color: #fff;
  margin-bottom: 4px;
}
.slogan { font-size: 13px; color: var(--color-gold-light); opacity: 0.8; }

.footer-links {
  display: flex;
  gap: 64px;
  justify-content: flex-end;
}
.col h4 {
  font-size: 13px;
  color: var(--color-gold);
  margin-bottom: 16px;
  font-weight: 600;
  letter-spacing: 0.1em;
}
.col a {
  display: block;
  font-size: 14px;
  margin-bottom: 10px;
  transition: var(--transition);
}
.col a:hover { color: #fff; }

.footer-copy {
  grid-column: 1 / -1;
  padding-top: 32px;
  border-top: 1px solid rgba(255,255,255,0.08);
  font-size: 13px;
  color: rgba(255,255,255,0.4);
  text-align: center;
}

@media (max-width: 768px) {
  .footer-inner { grid-template-columns: 1fr; }
  .footer-links { justify-content: flex-start; }
}
</style>
