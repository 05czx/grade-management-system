import axios from 'axios'
import { ElMessage } from 'element-plus'
import { getToken, removeToken, removeStoredUser } from '@/utils/auth'

/**
 * Axios 实例：统一 baseURL、超时时间、JWT 请求头与响应结果解包。
 * 后端统一返回结构：{ code, message, data }，code === 200 表示成功。
 */
const service = axios.create({
  baseURL: '/api',
  timeout: 15000
})

// 请求拦截器：自动携带 JWT
service.interceptors.request.use(
  (config) => {
    const token = getToken()
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// 响应拦截器：解包 Result，统一处理业务错误与 HTTP 错误
service.interceptors.response.use(
  (response) => {
    // 文件下载（blob）直接返回完整响应，由调用方处理
    if (response.config.responseType === 'blob') {
      return response
    }
    const res = response.data
    if (res && typeof res === 'object' && 'code' in res) {
      if (res.code === 200) {
        return res.data
      }
      ElMessage.error(res.message || '请求失败')
      return Promise.reject(new Error(res.message || '请求失败'))
    }
    return res
  },
  (error) => {
    const response = error.response
    if (!response) {
      const message = error.code === 'ECONNABORTED'
        ? '请求超时，请稍后重试'
        : '网络异常，请检查后端服务是否启动'
      ElMessage.error(message)
      return Promise.reject(error)
    }

    const { status, data } = response
    let message = '请求失败'
    if (data instanceof Blob) {
      message = '文件下载失败'
    } else if (data && data.message) {
      message = data.message
    }

    if (status === 401) {
      // 登录过期 / 未登录 / 密码错误：清理本地凭证
      removeToken()
      removeStoredUser()
      ElMessage.error(message || '登录已过期，请重新登录')
      if (!window.location.pathname.startsWith('/login')) {
        const redirect = encodeURIComponent(window.location.pathname + window.location.search)
        window.location.href = `/login?redirect=${redirect}`
      }
    } else if (status === 403) {
      ElMessage.error(message || '无权限访问该资源')
    } else {
      ElMessage.error(message || `请求失败（${status}）`)
    }
    return Promise.reject(new Error(message))
  }
)

export default service
