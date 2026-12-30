/**
 * 本地登录凭证存储工具：统一管理 token 与用户信息在 localStorage 中的读写。
 */
const TOKEN_KEY = 'grade_token'
const USER_KEY = 'grade_user_info'

export function getToken() {
  return localStorage.getItem(TOKEN_KEY) || ''
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function removeToken() {
  localStorage.removeItem(TOKEN_KEY)
}

export function getStoredUser() {
  try {
    const raw = localStorage.getItem(USER_KEY)
    return raw ? JSON.parse(raw) : null
  } catch (e) {
    return null
  }
}

export function setStoredUser(user) {
  localStorage.setItem(USER_KEY, JSON.stringify(user || {}))
}

export function removeStoredUser() {
  localStorage.removeItem(USER_KEY)
}
