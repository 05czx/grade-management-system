/**
 * 通用字典与格式化工具。
 */

export const AUDIT_STATUS_MAP = {
  0: { label: '未提交', type: 'info' },
  1: { label: '待审核', type: 'warning' },
  2: { label: '已通过', type: 'success' },
  3: { label: '已驳回', type: 'danger' }
}

export function auditStatusLabel(status) {
  if (status === null || status === undefined) return '未录入'
  return AUDIT_STATUS_MAP[status]?.label || '未知'
}

export function auditStatusType(status) {
  if (status === null || status === undefined) return 'info'
  return AUDIT_STATUS_MAP[status]?.type || 'info'
}

export const ROLE_LABELS = { ADMIN: '管理员', TEACHER: '教师', STUDENT: '学生' }
export const ROLE_TAG_TYPES = { ADMIN: 'danger', TEACHER: 'success', STUDENT: 'primary' }

export function roleLabel(role) {
  return ROLE_LABELS[role] || role || '未知'
}

export function roleTagType(role) {
  return ROLE_TAG_TYPES[role] || 'info'
}

export const COURSE_TYPE_LABELS = { 1: '必修', 2: '选修' }
export const ASSESSMENT_TYPE_LABELS = { 1: '考试', 2: '考查' }
export const GENDER_LABELS = { 0: '未知', 1: '男', 2: '女' }
export const ENABLE_LABELS = { 1: '启用', 0: '停用' }

/** 成绩保留两位小数，空值显示 — */
export function formatScore(value) {
  if (value === null || value === undefined || value === '') return '—'
  const num = Number(value)
  return Number.isNaN(num) ? String(value) : num.toFixed(2)
}

/** 后端 LocalDateTime（ISO 字符串）格式化：yyyy-MM-dd HH:mm:ss */
export function formatDateTime(value) {
  if (!value) return '—'
  const date = new Date(typeof value === 'string' ? value.replace(' ', 'T') : value)
  if (Number.isNaN(date.getTime())) return String(value)
  const pad = (n) => String(n).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}:${pad(date.getSeconds())}`
}

/** 学期序号文本 */
export function termText(term) {
  if (term === 1) return '第一学期'
  if (term === 2) return '第二学期'
  return term === null || term === undefined ? '—' : String(term)
}
