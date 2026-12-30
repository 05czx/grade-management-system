<template>
  <div class="dashboard page-container">
    <!-- 欢迎横幅 -->
    <div class="welcome-banner">
      <div class="welcome-left">
        <div class="welcome-avatar">{{ (userStore.realName || 'U').charAt(0).toUpperCase() }}</div>
        <div>
          <h2 class="welcome-title">你好，{{ userStore.realName }} 👋</h2>
          <p class="welcome-sub">{{ greeting }}</p>
        </div>
      </div>
      <div class="welcome-right">
        <span class="welcome-role">{{ currentRole.label }}</span>
        <span class="welcome-date">{{ today }}</span>
      </div>
    </div>

    <!-- 角色功能入口 -->
    <div class="section-title">我的功能</div>
    <div class="feature-grid">
      <el-card
        v-for="item in roleFeatures"
        :key="item.path"
        shadow="hover"
        class="feature-card"
        @click="router.push(item.path)"
      >
        <div class="feature-head">
          <div class="feature-icon" :style="{ background: item.color + '1a', color: item.color }">
            <el-icon :size="26"><component :is="item.icon" /></el-icon>
          </div>
          <div class="feature-title">{{ item.title }}</div>
          <el-icon class="feature-arrow"><ArrowRight /></el-icon>
        </div>
        <p class="feature-desc">{{ item.desc }}</p>
        <span class="feature-enter">进入功能 →</span>
      </el-card>
    </div>

    <!-- 快捷说明 -->
    <el-card class="tip-card" shadow="never">
      <div class="tip-title">
        <el-icon><InfoFilled /></el-icon>
        <span>快捷说明</span>
      </div>
      <ul class="tip-list">
        <li>左侧菜单根据当前登录角色动态展示：管理员、教师、学生进入系统后看到的菜单不同。</li>
        <li>成绩审核流程：教师录入并提交 → 管理员审核通过 / 驳回 → 审核通过后成绩对学生可见。</li>
        <li>演示账号：管理员 <code>admin</code>、教师 <code>T1001</code>、学生 <code>2023010101</code>，密码均为 <code>123456</code>。</li>
      </ul>
    </el-card>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowRight, InfoFilled } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

const roleMeta = {
  ADMIN: {
    label: '管理员',
    greeting: '欢迎使用大学成绩管理系统，祝您工作顺利！'
  },
  TEACHER: {
    label: '教师',
    greeting: '欢迎使用大学成绩管理系统，祝您教学顺利！'
  },
  STUDENT: {
    label: '学生',
    greeting: '欢迎使用大学成绩管理系统，祝您学业进步！'
  }
}

const features = {
  ADMIN: [
    {
      title: '成绩查询与审核',
      icon: 'List',
      color: '#4f7cff',
      path: '/admin/grades',
      desc: '按专业 / 班级 / 课程 / 学期多条件查询成绩，对教师提交的成绩进行通过或驳回审核，并支持导出成绩明细。'
    },
    {
      title: '成绩统计',
      icon: 'DataAnalysis',
      color: '#13b497',
      path: '/admin/statistics',
      desc: '查看平均分、最高分、最低分、及格率、优秀率与分数段分布，并按教学班汇总、导出统计报表。'
    },
    {
      title: '基础数据管理',
      icon: 'Setting',
      color: '#f59e0b',
      path: '/admin/basic',
      desc: '维护专业、班级、课程与用户账号等基础数据，支持新增、编辑、启停与密码重置。'
    }
  ],
  TEACHER: [
    {
      title: '成绩录入',
      icon: 'EditPen',
      color: '#4f7cff',
      path: '/teacher/grades',
      desc: '查看本人所授教学班的学生名单，批量录入或修改平时、期末成绩（自动计算总评：平时40% + 期末60%），并提交审核。'
    }
  ],
  STUDENT: [
    {
      title: '我的成绩',
      icon: 'Document',
      color: '#4f7cff',
      path: '/student/grades',
      desc: '按学期查看个人成绩单，自动计算 4.0 制 GPA，并以图表形式展示成绩分布。'
    }
  ]
}

const currentRole = computed(() => roleMeta[userStore.role] || { label: '未知角色', greeting: '' })
const greeting = computed(() => currentRole.value.greeting)
const roleFeatures = computed(() => features[userStore.role] || [])

const today = computed(() => {
  const d = new Date()
  const weekdays = ['日', '一', '二', '三', '四', '五', '六']
  return `${d.getFullYear()} 年 ${d.getMonth() + 1} 月 ${d.getDate()} 日 星期${weekdays[d.getDay()]}`
})
</script>

<style scoped>
.welcome-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  flex-wrap: wrap;
  padding: 28px 30px;
  border-radius: 16px;
  color: #fff;
  background:
    radial-gradient(circle at 88% 10%, rgba(255, 255, 255, 0.22) 0%, transparent 42%),
    linear-gradient(120deg, #3d63e0 0%, #4f7cff 55%, #6a8dff 100%);
  box-shadow: 0 10px 28px rgba(79, 124, 255, 0.3);
}

.welcome-left {
  display: flex;
  align-items: center;
  gap: 18px;
}

.welcome-avatar {
  width: 58px;
  height: 58px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.22);
  border: 2px solid rgba(255, 255, 255, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: 700;
  flex-shrink: 0;
}

.welcome-title {
  margin: 0 0 6px;
  font-size: 22px;
  font-weight: 700;
}

.welcome-sub {
  margin: 0;
  font-size: 13px;
  opacity: 0.88;
}

.welcome-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.welcome-role {
  padding: 4px 14px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.4);
  font-size: 13px;
  font-weight: 600;
}

.welcome-date {
  font-size: 13px;
  opacity: 0.9;
}

.section-title {
  font-size: 15px;
  font-weight: 700;
  color: #1f2937;
  margin: 2px 0 -4px;
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 16px;
}

.feature-card {
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  border-radius: 14px;
}

.feature-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 10px 26px rgba(31, 45, 61, 0.12) !important;
}

.feature-head {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.feature-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.feature-title {
  flex: 1;
  font-size: 16px;
  font-weight: 700;
  color: #1f2937;
}

.feature-arrow {
  color: #c0c8d8;
}

.feature-desc {
  margin: 0 0 12px;
  color: #6b7280;
  font-size: 13px;
  line-height: 1.7;
  min-height: 44px;
}

.feature-enter {
  color: #4f7cff;
  font-size: 13px;
  font-weight: 600;
}

.tip-card {
  border-radius: 14px;
}

.tip-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
  font-weight: 700;
  color: #1f2937;
  margin-bottom: 10px;
}

.tip-title .el-icon {
  color: #4f7cff;
}

.tip-list {
  margin: 0;
  padding-left: 18px;
  color: #6b7280;
  font-size: 13px;
  line-height: 2;
}

.tip-list code {
  padding: 1px 6px;
  border-radius: 4px;
  background: #eef3ff;
  color: #2f54eb;
  font-family: Consolas, Monaco, monospace;
}
</style>
