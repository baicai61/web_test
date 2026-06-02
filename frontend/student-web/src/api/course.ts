import http from './http'

export interface Course {
  id: number
  title: string
  subtitle?: string
  cover_url?: string
  price: number
  original_price?: number
  trial_seconds: number
  description?: string
  chapters?: Array<{
    id: number
    title: string
    sort_order?: number
    videos: Array<{ id: number; title: string; duration_seconds: number }>
  }>
}

export interface Banner {
  id: number
  title: string
  imageUrl: string
  linkUrl: string
}

export interface Category {
  id: number
  name: string
  icon: string
}

export interface PlayUrlResponse {
  url: string
  type: string
  trialSeconds?: number
  trial_seconds?: number
  purchased?: boolean
  videoId?: number
  resumeSeconds?: number
  resume_seconds?: number
}

export const authApi = {
  login: (username: string, password: string) =>
    http.post<any, { access_token: string; user: { id: number; username: string; phone?: string } }>(
      '/auth/login',
      { username, password },
    ),
  register: (username: string, password: string, phone?: string) =>
    http.post<any, { access_token: string; user: { id: number; username: string } }>(
      '/auth/register',
      { username, password, phone },
    ),
  me: () => http.get<any, { id: number; username: string; phone?: string }>('/auth/me'),
}

export const contentApi = {
  home: () =>
    http.get<any, { banners: Banner[]; categories: Category[]; recommendedCourses: Course[] }>('/content/home'),
}

export const courseApi = {
  list: (params?: { page?: number; pageSize?: number; keyword?: string; category?: string }) =>
    http.get<any, { items: Course[]; total: number }>('/courses', { params }),
  detail: (id: number) => http.get<any, Course>(`/courses/${id}`),
  playUrl: (id: number, type: 'trial' | 'full' = 'trial', videoId?: number) =>
    http.get<any, PlayUrlResponse>(`/courses/${id}/play-url`, {
      params: { type, video_id: videoId },
    }),
}

export const learningApi = {
  summary: () =>
    http.get<any, { purchasedCourses: number; completedVideos: number; studyMinutes: number; streakDays: number }>(
      '/learning/summary',
    ),
  courseProgress: (courseId: number) =>
    http.get<any, { progressPercent: number; videos: Record<string, { progressSeconds: number; completed: boolean }> }>(
      `/learning/courses/${courseId}`,
    ),
  saveProgress: (payload: {
    video_id: number
    course_id: number
    progress_seconds: number
    duration_seconds: number
  }) => http.post('/learning/progress', payload),
}

export const practiceApi = {
  access: () =>
    http.get<any, { unlocked: boolean; purchasedCourseCount: number; requirement?: string }>(
      '/practice/access',
    ),
  categories: () =>
    http.get<any, { items: Array<{ id: string; name: string; icon: string; modules: string[] }> }>(
      '/practice/categories',
    ),
  framework: () =>
    http.get<
      any,
      {
        total: number
        targetTotal: number
        categories: Array<{
          id: string
          name: string
          target: number
          count: number
          modules: Array<{ name: string; target: number; count: number }>
        }>
      }
    >('/practice/framework'),
  questions: (params?: { category?: string; module?: string; limit?: number }) =>
    http.get<any, { items: Array<{ id: number; module: string; stem: string }>; total: number }>(
      '/practice/questions',
      { params },
    ),
  detail: (id: number) =>
    http.get<any, { id: number; stem: string; options: string[]; module: string }>(`/practice/questions/${id}`),
  submit: (answers: Record<string, number>) => http.post<any, { correct: number; total: number; accuracy: number; results: unknown[] }>(
    '/practice/submit',
    { answers },
  ),
}

export const tradeApi = {
  addCart: (courseId: number) => http.post('/cart/items', { course_id: courseId }),
  getCart: () => http.get<any, { items: Array<{ courseId: number; title: string; price: number }> }>('/cart'),
  removeCart: (courseId: number) => http.delete(`/cart/items/${courseId}`),
  pricing: (courseIds: number[]) => http.post<any, { pay_amount: number; payAmount?: number }>('/pricing', { course_ids: courseIds }),
  addFavorite: (courseId: number) => http.post(`/favorites/${courseId}`),
  getFavorites: () =>
    http.get<any, { items: Array<{ courseId: number; title: string; coverUrl?: string; price: number }> }>('/favorites'),
}

export const orderApi = {
  create: (courseIds: number[]) =>
    http.post<any, { order_no: string; orderNo?: string; pay_amount: number }>('/orders', { course_ids: courseIds }),
  mockPay: (orderNo: string) => http.post('/orders/mock-pay', { order_no: orderNo }),
  list: () =>
    http.get<any, { items: Array<{ orderNo: string; payAmount: number; status: string; createdAt: string }> }>('/orders'),
  myCourses: () =>
    http.get<any, {
      items: Array<{ courseId: number; title: string; coverUrl?: string; progressPercent?: number }>
    }>('/orders/my-courses'),
}
