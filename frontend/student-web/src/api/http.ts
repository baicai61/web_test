import axios from 'axios'
import { useUserStore } from '@/stores/user'
import router from '@/router'

const http = axios.create({ baseURL: '/api/v1', timeout: 10000 })

http.interceptors.request.use((config) => {
  const userStore = useUserStore()
  if (userStore.token) {
    config.headers.Authorization = `Bearer ${userStore.token}`
  }
  return config
})

http.interceptors.response.use(
  (resp) => {
    const body = resp.data
    if (body.code !== 0) {
      if (body.code === 401) {
        useUserStore().logout()
        router.push('/login')
      }
      return Promise.reject(new Error(body.message))
    }
    return body.data
  },
  (err) => Promise.reject(err),
)

export default http
