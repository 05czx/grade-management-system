import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { login as loginApi, getCurrentUser, logout as logoutApi } from '@/api/auth'
import {
  getToken,
  setToken,
  removeToken,
  getStoredUser,
  setStoredUser,
  removeStoredUser
} from '@/utils/auth'

/**
 * 用户 Store：管理登录状态、当前用户信息与角色。
 * 采用 Composition API 写法（setup store），token 与 userInfo 持久化到 localStorage。
 */
export const useUserStore = defineStore('user', () => {
  const token = ref(getToken())
  const userInfo = ref(getStoredUser())

  const isLoggedIn = computed(() => Boolean(token.value))
  const role = computed(() => userInfo.value?.role || '')
  const realName = computed(() => userInfo.value?.realName || userInfo.value?.username || '')

  /**
   * 登录：调用后端接口，保存 token 与用户信息。
   */
  async function login(form) {
    const data = await loginApi(form) // request 拦截器已解包返回 Result.data
    token.value = data.token
    userInfo.value = data.userInfo
    setToken(data.token)
    setStoredUser(data.userInfo)
    return data
  }

  /**
   * 通过 /auth/me 拉取最新用户信息（路由守卫在本地缺少用户信息时调用）。
   */
  async function fetchUserInfo() {
    const data = await getCurrentUser()
    userInfo.value = data
    setStoredUser(data)
    return data
  }

  /**
   * 退出登录：调用后端退出接口并清理本地会话。
   */
  async function logout() {
    try {
      await logoutApi()
    } catch (e) {
      // 退出接口异常不影响本地清理
    }
    clearSession()
  }

  /**
   * 清空本地登录状态（token 失效或主动退出时使用）。
   */
  function clearSession() {
    token.value = ''
    userInfo.value = null
    removeToken()
    removeStoredUser()
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    role,
    realName,
    login,
    fetchUserInfo,
    logout,
    clearSession
  }
})
