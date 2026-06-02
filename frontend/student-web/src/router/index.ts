import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: () => import('@/views/HomeView.vue') },
    { path: '/login', component: () => import('@/views/LoginView.vue'), meta: { guest: true } },
    { path: '/register', component: () => import('@/views/RegisterView.vue'), meta: { guest: true } },
    { path: '/courses', component: () => import('@/views/CourseListView.vue') },
    { path: '/courses/:id', component: () => import('@/views/CourseDetailView.vue') },
    { path: '/practice', component: () => import('@/views/PracticeView.vue') },
    {
      path: '/practice/session',
      component: () => import('@/views/PracticeSessionView.vue'),
      meta: { auth: true, immersive: true },
    },
    { path: '/practice/wrong-book', component: () => import('@/views/WrongBookView.vue'), meta: { auth: true } },
    { path: '/practice/mock-exam', component: () => import('@/views/MockExamView.vue'), meta: { auth: true } },
    { path: '/dashboard', component: () => import('@/views/DashboardView.vue'), meta: { auth: true } },
    { path: '/cart', component: () => import('@/views/CartView.vue'), meta: { auth: true } },
    { path: '/my-courses', component: () => import('@/views/MyCoursesView.vue'), meta: { auth: true } },
    { path: '/favorites', component: () => import('@/views/FavoritesView.vue'), meta: { auth: true } },
    { path: '/orders', component: () => import('@/views/OrdersView.vue'), meta: { auth: true } },
    { path: '/profile', component: () => import('@/views/ProfileView.vue'), meta: { auth: true } },
  ],
})

router.beforeEach((to) => {
  const token = localStorage.getItem('token')
  if (to.meta.auth && !token) return '/login'
  if (to.meta.guest && token && (to.path === '/login' || to.path === '/register')) return '/'
})

export default router
