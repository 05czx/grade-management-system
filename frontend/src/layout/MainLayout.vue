<template>
  <el-container class="layout-container">
    <!-- 左侧边栏 -->
    <el-aside :width="isCollapse ? '64px' : '220px'" class="layout-aside">
      <div class="logo-area" @click="router.push('/dashboard')">
        <el-icon class="logo-icon"><School /></el-icon>
        <transition name="logo-fade">
          <span v-show="!isCollapse" class="logo-title">成绩管理系统</span>
        </transition>
      </div>

      <el-scrollbar class="menu-scroll">
        <el-menu
          :default-active="activeMenu"
          :collapse="isCollapse"
          :collapse-transition="false"
          router
          class="layout-menu"
        >
          <el-menu-item v-for="item in visibleMenus" :key="item.path" :index="item.path">
            <el-icon><component :is="item.meta.icon" /></el-icon>
            <template #title>{{ item.meta.title }}</template>
          </el-menu-item>
        </el-menu>
      </el-scrollbar>

      <div v-show="!isCollapse" class="aside-footer">
        <span>大学成绩管理系统</span>
        <span class="aside-footer-ver">v1.0.0</span>
      </div>
    </el-aside>

    <!-- 右侧主体 -->
    <el-container class="layout-right">
      <el-header class="layout-header">
        <div class="header-left">
          <div class="collapse-btn" :title="isCollapse ? '展开菜单' : '收起菜单'" @click="toggleCollapse">
            <el-icon :size="20"><component :is="isCollapse ? Expand : Fold" /></el-icon>
          </div>
          <el-breadcrumb separator="/" class="breadcrumb">
            <el-breadcrumb-item
              v-for="(item, index) in breadcrumbs"
              :key="item.title + index"
              :to="index < breadcrumbs.length - 1 ? { path: item.path } : undefined"
            >
              {{ item.title }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>

        <div class="header-right">
          <el-tag :type="roleTagType" effect="light" round class="role-tag">{{ roleLabel }}</el-tag>
          <el-dropdown trigger="click" @command="handleCommand">
            <div class="user-trigger">
              <el-avatar :size="34" class="user-avatar">{{ avatarText }}</el-avatar>
              <div class="user-meta">
                <span class="user-name">{{ userStore.realName }}</span>
                <span class="user-account">{{ userStore.userInfo?.username }}</span>
              </div>
              <el-icon class="user-arrow"><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item disabled>当前账号：{{ userStore.userInfo?.username }}</el-dropdown-item>
                <el-dropdown-item divided command="dashboard">
                  <el-icon><HomeFilled /></el-icon>返回首页
                </el-dropdown-item>
                <el-dropdown-item command="logout">
                  <el-icon><SwitchButton /></el-icon>退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-main class="layout-main">
        <router-view v-slot="{ Component }">
          <transition name="fade-transform" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowDown, Expand, Fold, HomeFilled, School, SwitchButton } from '@element-plus/icons-vue'
import { menuRoutes } from '@/router'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const COLLAPSE_KEY = 'grade_sidebar_collapsed'
const isCollapse = ref(window.innerWidth < 992 || localStorage.getItem(COLLAPSE_KEY) === '1')

// 根据当前用户角色过滤菜单
const visibleMenus = computed(() =>
  menuRoutes.filter((item) => {
    const meta = item.meta || {}
    return !meta.hidden && Array.isArray(meta.roles) && meta.roles.includes(userStore.role)
  })
)

const activeMenu = computed(() => route.path)

const roleLabels = { ADMIN: '管理员', TEACHER: '教师', STUDENT: '学生' }
const roleTagTypes = { ADMIN: 'danger', TEACHER: 'success', STUDENT: 'primary' }
const roleLabel = computed(() => roleLabels[userStore.role] || '未知角色')
const roleTagType = computed(() => roleTagTypes[userStore.role] || 'info')
const avatarText = computed(() => (userStore.realName || 'U').charAt(0).toUpperCase())

// 面包屑：首页 + 当前页面标题
const breadcrumbs = computed(() => {
  const list = [{ title: '首页', path: '/dashboard' }]
  if (route.path !== '/dashboard' && route.meta?.title) {
    list.push({ title: route.meta.title, path: '' })
  }
  return list
})

function toggleCollapse() {
  isCollapse.value = !isCollapse.value
  localStorage.setItem(COLLAPSE_KEY, isCollapse.value ? '1' : '0')
}

function handleResize() {
  if (window.innerWidth < 992) {
    isCollapse.value = true
  }
}

async function handleCommand(command) {
  if (command === 'dashboard') {
    router.push('/dashboard')
    return
  }
  if (command === 'logout') {
    try {
      await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '确定退出',
        cancelButtonText: '取消',
        type: 'warning'
      })
    } catch (e) {
      return
    }
    await userStore.logout()
    ElMessage.success('已退出登录')
    router.replace('/login')
  }
}

onMounted(() => {
  window.addEventListener('resize', handleResize)
  handleResize()
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.layout-container {
  height: 100vh;
  overflow: hidden;
}

/* ---------- 侧边栏 ---------- */
.layout-aside {
  background: linear-gradient(180deg, #14213d 0%, #0d1729 100%);
  transition: width 0.25s ease;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.logo-area {
  height: 60px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 16px;
  color: #fff;
  cursor: pointer;
  white-space: nowrap;
  flex-shrink: 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.06);
}

.logo-icon {
  font-size: 26px;
  color: #6f93ff;
  flex-shrink: 0;
}

.logo-title {
  font-size: 16px;
  font-weight: 600;
  letter-spacing: 1px;
}

.logo-fade-enter-active,
.logo-fade-leave-active {
  transition: opacity 0.2s ease;
}

.logo-fade-enter-from,
.logo-fade-leave-to {
  opacity: 0;
}

.menu-scroll {
  flex: 1;
  min-height: 0;
}

.layout-menu {
  border-right: none;
  background: transparent;
  padding: 8px 0;
}

.layout-menu :deep(.el-menu-item) {
  height: 48px;
  line-height: 48px;
  color: #b8c4da;
  border-radius: 8px;
}

.layout-menu:not(.el-menu--collapse) :deep(.el-menu-item) {
  margin: 4px 10px;
}

.layout-menu :deep(.el-menu-item:hover) {
  background-color: rgba(255, 255, 255, 0.08);
  color: #fff;
}

.layout-menu :deep(.el-menu-item.is-active) {
  color: #fff;
  background: linear-gradient(90deg, #4f7cff 0%, #3b5fe0 100%);
  box-shadow: 0 4px 12px rgba(79, 124, 255, 0.35);
}

.aside-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.38);
  white-space: nowrap;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
  flex-shrink: 0;
}

.aside-footer-ver {
  color: rgba(255, 255, 255, 0.28);
}

/* ---------- 右侧主体 ---------- */
.layout-right {
  min-width: 0;
  flex-direction: column;
}

.layout-header {
  height: 60px;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  box-shadow: 0 1px 6px rgba(31, 45, 61, 0.06);
  z-index: 10;
  flex-shrink: 0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 14px;
  min-width: 0;
}

.collapse-btn {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  cursor: pointer;
  color: #4b5563;
  transition: all 0.2s ease;
  flex-shrink: 0;
}

.collapse-btn:hover {
  background: #eef3ff;
  color: #4f7cff;
}

.breadcrumb :deep(.el-breadcrumb__inner) {
  color: #6b7280;
  font-weight: 400;
}

.breadcrumb :deep(.el-breadcrumb__item:last-child .el-breadcrumb__inner) {
  color: #1f2937;
  font-weight: 600;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 14px;
}

.role-tag {
  font-weight: 500;
}

.user-trigger {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  padding: 4px 6px;
  border-radius: 10px;
  transition: background 0.2s ease;
}

.user-trigger:hover {
  background: #f3f6fb;
}

.user-avatar {
  background: linear-gradient(135deg, #4f7cff, #2f54eb);
  color: #fff;
  font-weight: 600;
  flex-shrink: 0;
}

.user-meta {
  display: flex;
  flex-direction: column;
  line-height: 1.25;
}

.user-name {
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
}

.user-account {
  font-size: 12px;
  color: #9ca3af;
}

.user-arrow {
  color: #9ca3af;
  font-size: 12px;
}

.layout-main {
  padding: 20px;
  overflow-y: auto;
  background: #f3f6fb;
  flex: 1;
}

/* ---------- 响应式适配 ---------- */
@media (max-width: 768px) {
  .layout-header {
    padding: 0 12px;
  }

  .header-left {
    gap: 8px;
  }

  .layout-main {
    padding: 12px;
  }

  .user-meta,
  .role-tag {
    display: none;
  }
}
</style>
