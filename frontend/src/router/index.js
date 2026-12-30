import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

/**
 * 布局内的菜单路由：meta.roles 控制哪些角色可见 / 可访问。
 * 侧边栏菜单根据当前用户角色从该数组中动态过滤生成。
 */
export const menuRoutes = [
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/views/dashboard/DashboardView.vue'),
    meta: {
      title: '首页',
      icon: 'HomeFilled',
      roles: ['ADMIN', 'TEACHER', 'STUDENT']
    }
  },
  {
    path: '/admin/grades',
    name: 'AdminGrades',
    component: () => import('@/views/admin/GradeManageView.vue'),
    meta: {
      title: '成绩查询与审核',
      icon: 'List',
      roles: ['ADMIN']
    }
  },
  {
    path: '/admin/statistics',
    name: 'AdminStatistics',
    component: () => import('@/views/admin/StatisticsView.vue'),
    meta: {
      title: '成绩统计',
      icon: 'DataAnalysis',
      roles: ['ADMIN']
    }
  },
  {
    path: '/admin/basic',
    name: 'AdminBasic',
    component: () => import('@/views/admin/BasicDataView.vue'),
    meta: {
      title: '基础数据管理',
      icon: 'Setting',
      roles: ['ADMIN']
    }
  },
  {
    path: '/teacher/grades',
    name: 'TeacherGrades',
    component: () => import('@/views/teacher/GradeEntryView.vue'),
    meta: {
      title: '成绩录入',
      icon: 'EditPen',
      roles: ['TEACHER']
    }
  },
  {
    path: '/student/grades',
    name: 'StudentGrades',
    component: () => import('@/views/student/MyGradesView.vue'),
    meta: {
      title: '我的成绩',
      icon: 'Document',
      roles: ['STUDENT']
    }
  }
]

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/LoginView.vue'),
    meta: { title: '登录', public: true }
  },
  {
    path: '/',
    component: () => import('@/layout/MainLayout.vue'),
    redirect: '/dashboard',
    children: [
      ...menuRoutes,
      {
        path: '/403',
        name: 'Forbidden',
        component: () => import('@/views/error/ForbiddenView.vue'),
        meta: { title: '无权限访问', hidden: true, roles: ['ADMIN', 'TEACHER', 'STUDENT'] }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/error/NotFoundView.vue'),
    meta: { title: '页面不存在', public: true }
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior: () => ({ top: 0 })
})

/**
 * 全局前置守卫：
 * 1. 未登录访问受保护页面 → 跳转登录页并携带 redirect；
 * 2. 已登录但本地缺少用户信息 → 调用 /auth/me 拉取（失败则清理会话回登录页）；
 * 3. 已登录但角色不满足 meta.roles → 跳转 403 页面。
 */
router.beforeEach(async (to) => {
  const userStore = useUserStore()

  // 免登录页面（登录页、404 等）
  if (to.meta.public) {
    if (to.path === '/login' && userStore.isLoggedIn) {
      return { path: '/dashboard' }
    }
    return true
  }

  if (!userStore.isLoggedIn) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }

  if (!userStore.userInfo) {
    try {
      await userStore.fetchUserInfo()
    } catch (e) {
      userStore.clearSession()
      return { path: '/login', query: { redirect: to.fullPath } }
    }
  }

  const roles = to.meta.roles
  if (Array.isArray(roles) && roles.length > 0 && !roles.includes(userStore.role)) {
    return { path: '/403' }
  }
  return true
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} - 大学成绩管理系统` : '大学成绩管理系统'
})

export default router
