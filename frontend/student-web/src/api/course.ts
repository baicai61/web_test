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
  dashboard: () =>
    http.get<any, {
      video: { purchasedCourses: number; completedVideos: number; studyMinutes: number; streakDays: number }
      practice: {
        totalAnswered: number
        totalCorrect: number
        accuracy: number
        wrongCount: number
        sessionsCount: number
        moduleStats: Array<{ module: string; category: string; answered: number; accuracy: number }>
        recentSessions: Array<{ sessionId: number; title: string; mode: string; accuracy: number; totalQuestions: number; finishedAt: string }>
      } | null
      practiceUnlocked: boolean
      todayAnswered: number
      wrongCount: number
      suggestedAction: string
    }>('/learning/dashboard'),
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
  startModule: (payload: { category: string; module: string }) =>
    http.post<any, {
      sessionId: number
      category: string
      module: string
      total: number
      items: Array<{ id: number; module: string; stem: string }>
    }>('/practice/modules/start', payload),
  detail: (id: number) =>
    http.get<any, { id: number; stem: string; options: string[]; module: string }>(`/practice/questions/${id}`),
  submit: (
    answers: Record<string, number>,
    opts?: { sessionId?: number; finish?: boolean; durationSeconds?: number; correct?: number; total?: number },
  ) =>
    http.post<any, { correct: number; total: number; accuracy: number; results: unknown[]; sessionId?: number }>(
      '/practice/submit',
      {
        answers,
        sessionId: opts?.sessionId,
        finish: opts?.finish,
        durationSeconds: opts?.durationSeconds,
        correct: opts?.correct,
        total: opts?.total,
      },
    ),
  recommend: (params?: { count?: number; strategy?: string }) =>
    http.get<any, { strategy: string; reason: string; total: number; items: Array<{ id: number; module: string; stem: string }> }>(
      '/practice/recommend',
      { params },
    ),
  wrongBook: () =>
    http.get<any, { total: number; items: Array<{ questionId: number; module: string; stem: string; wrongCount: number; lastWrongAt: string }> }>(
      '/practice/wrong-book',
    ),
  markWrongMastered: (questionId: number) =>
    http.delete<any, { questionId: number; mastered: boolean }>(`/practice/wrong-book/${questionId}`),
  startWrongBookSession: () =>
    http.post<any, { sessionId: number; total: number; questionIds: number[] }>('/practice/wrong-book/session'),
  stats: () => http.get<any, Record<string, unknown>>('/practice/stats'),
  mockExams: () =>
    http.get<any, { items: Array<{ id: string; title: string; description: string; durationMinutes: number; questionCount: number }> }>(
      '/practice/mock-exams',
    ),
  startMockExam: (examId: string) =>
    http.post<any, { sessionId: number; title: string; durationMinutes: number; total: number; items: Array<{ id: number; module: string; stem: string }> }>(
      `/practice/mock-exams/${examId}/start`,
    ),
  getSession: (sessionId: number) =>
    http.get<any, { sessionId: number; mode: string; title: string; durationMinutes?: number; total: number; items: Array<{ id: number; module: string; stem: string }> }>(
      `/practice/sessions/${sessionId}`,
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
