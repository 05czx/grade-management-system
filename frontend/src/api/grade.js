import request from '@/utils/request'

// ============================== 教师端 ==============================

/** 教师所授教学班列表（可选按学期筛选） */
export function getMyTeachingClasses(params) {
  return request.get('/teacher/teaching-classes', { params })
}

/** 教学班学生名单 + 已有成绩 */
export function getTeachingClassStudents(teachingClassId) {
  return request.get(`/teacher/teaching-classes/${teachingClassId}/students`)
}

/** 批量保存成绩（草稿） */
export function saveGrades(data) {
  return request.post('/teacher/grades/save', data)
}

/** 提交教学班成绩审核 */
export function submitGrades(data) {
  return request.post('/teacher/grades/submit', data)
}

// ============================== 管理员端 ==============================

/** 多条件分页查询成绩 */
export function getGradePage(params) {
  return request.get('/admin/grades/page', { params })
}

/** 批量审核成绩：action = APPROVE / REJECT */
export function auditGrades(data) {
  return request.post('/admin/grades/audit', data)
}

/** 成绩统计（仅已通过） */
export function getGradeStatistics(params) {
  return request.get('/admin/grades/statistics', { params })
}

/** 成绩查询筛选项：专业 / 班级 / 课程 / 学期 */
export function getGradeFilterOptions() {
  return request.get('/admin/grades/filter-options')
}

/** 导出成绩明细 CSV（返回完整响应，用于下载） */
export function exportGrades(params) {
  return request.get('/admin/grades/export', { params, responseType: 'blob' })
}

/** 导出成绩统计 CSV（返回完整响应，用于下载） */
export function exportGradeStatistics(params) {
  return request.get('/admin/grades/statistics/export', { params, responseType: 'blob' })
}

// ============================== 学生端 ==============================

/** 个人成绩单（仅审核通过），可选 semesterId */
export function getTranscript(params) {
  return request.get('/student/grades/transcript', { params })
}

/** GPA（总 GPA 与各学期 GPA），可选 semesterId */
export function getGpa(params) {
  return request.get('/student/grades/gpa', { params })
}

/** 成绩分布，可选 semesterId */
export function getDistribution(params) {
  return request.get('/student/grades/distribution', { params })
}
