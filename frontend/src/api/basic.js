import request from '@/utils/request'

/** 基础数据表单下拉选项：学院 / 专业 / 班级 / 教师 */
export function getBasicOptions() {
  return request.get('/admin/basic/options')
}

// ============================== 专业 ==============================

export function getMajorPage(params) {
  return request.get('/admin/majors/page', { params })
}

export function createMajor(data) {
  return request.post('/admin/majors', data)
}

export function updateMajor(id, data) {
  return request.put(`/admin/majors/${id}`, data)
}

export function deleteMajor(id) {
  return request.delete(`/admin/majors/${id}`)
}

// ============================== 班级 ==============================

export function getClassPage(params) {
  return request.get('/admin/classes/page', { params })
}

export function createClass(data) {
  return request.post('/admin/classes', data)
}

export function updateClass(id, data) {
  return request.put(`/admin/classes/${id}`, data)
}

export function deleteClass(id) {
  return request.delete(`/admin/classes/${id}`)
}

// ============================== 课程 ==============================

export function getCoursePage(params) {
  return request.get('/admin/courses/page', { params })
}

export function createCourse(data) {
  return request.post('/admin/courses', data)
}

export function updateCourse(id, data) {
  return request.put(`/admin/courses/${id}`, data)
}

export function deleteCourse(id) {
  return request.delete(`/admin/courses/${id}`)
}

// ============================== 用户 ==============================

export function getUserPage(params) {
  return request.get('/admin/users/page', { params })
}

export function createUser(data) {
  return request.post('/admin/users', data)
}

export function updateUser(id, data) {
  return request.put(`/admin/users/${id}`, data)
}

export function resetUserPassword(id) {
  return request.put(`/admin/users/${id}/reset-password`)
}
