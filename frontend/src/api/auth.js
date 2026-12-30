import request from '@/utils/request'

/**
 * 登录：{ username, password }，返回 { token, tokenType, expiresIn, userInfo }
 */
export function login(data) {
  return request.post('/auth/login', data)
}

/**
 * 获取当前登录用户信息（用于刷新页面后校验 token 是否有效）
 */
export function getCurrentUser() {
  return request.get('/auth/me')
}

/**
 * 退出登录（无状态 JWT 下由前端清除本地令牌，后端返回成功提示）
 */
export function logout() {
  return request.post('/auth/logout')
}
