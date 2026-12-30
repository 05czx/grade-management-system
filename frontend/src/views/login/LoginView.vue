<template>
  <div class="login-page">
    <div class="bg-circle circle-1"></div>
    <div class="bg-circle circle-2"></div>
    <div class="bg-circle circle-3"></div>

    <div class="login-card">
      <!-- 左侧品牌区 -->
      <div class="login-brand">
        <div class="brand-logo">
          <el-icon :size="30"><School /></el-icon>
        </div>
        <h1 class="brand-title">大学成绩管理系统</h1>
        <p class="brand-subtitle">University Grade Management System</p>
        <ul class="brand-features">
          <li>
            <el-icon><CircleCheckFilled /></el-icon>
            <span>管理员 / 教师 / 学生多角色协同</span>
          </li>
          <li>
            <el-icon><CircleCheckFilled /></el-icon>
            <span>成绩录入、审核、统计全流程闭环</span>
          </li>
          <li>
            <el-icon><CircleCheckFilled /></el-icon>
            <span>GPA 计算与多维成绩分析</span>
          </li>
        </ul>
      </div>

      <!-- 右侧登录表单 -->
      <div class="login-form-panel">
        <div class="mobile-brand">
          <el-icon :size="28"><School /></el-icon>
          <span>大学成绩管理系统</span>
        </div>
        <h2 class="form-title">欢迎登录</h2>
        <p class="form-subtitle">请使用管理员账号、教师工号或学生学号登录</p>

        <el-form ref="formRef" :model="form" :rules="rules" size="large" @keyup.enter="handleLogin">
          <el-form-item prop="username">
            <el-input
              v-model="form.username"
              placeholder="管理员账号 / 教师工号 / 学号"
              :prefix-icon="User"
              clearable
              autocomplete="username"
            />
          </el-form-item>
          <el-form-item prop="password">
            <el-input
              v-model="form.password"
              type="password"
              placeholder="密码"
              :prefix-icon="Lock"
              show-password
              autocomplete="current-password"
            />
          </el-form-item>
          <el-button type="primary" class="login-btn" :loading="loading" @click="handleLogin">
            {{ loading ? '登录中...' : '登 录' }}
          </el-button>
        </el-form>

        <div class="demo-box">
          <div class="demo-title">演示账号（点击填充，密码均为 123456）</div>
          <div class="demo-accounts">
            <el-button size="small" round @click="fillDemo('admin')">管理员 admin</el-button>
            <el-button size="small" round @click="fillDemo('T1001')">教师 T1001</el-button>
            <el-button size="small" round @click="fillDemo('2023010101')">学生 2023010101</el-button>
          </div>
        </div>
      </div>
    </div>

    <div class="login-footer">© 2026 大学成绩管理系统 · 课程设计</div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { CircleCheckFilled, Lock, School, User } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const formRef = ref()
const loading = ref(false)
const form = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

function fillDemo(username) {
  form.username = username
  form.password = '123456'
}

async function handleLogin() {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    await userStore.login({ username: form.username.trim(), password: form.password })
    ElMessage.success('登录成功')
    const redirect = typeof route.query.redirect === 'string' && route.query.redirect
      ? route.query.redirect
      : '/dashboard'
    router.replace(redirect)
  } catch (e) {
    // 错误提示由 axios 响应拦截器统一处理
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  position: relative;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 24px;
  overflow: hidden;
  background:
    radial-gradient(circle at 15% 20%, #dbe7ff 0%, transparent 45%),
    radial-gradient(circle at 85% 80%, #d9f2ff 0%, transparent 40%),
    linear-gradient(135deg, #eef3ff 0%, #f7f9ff 50%, #eaf4ff 100%);
}

.bg-circle {
  position: absolute;
  border-radius: 50%;
  pointer-events: none;
}

.circle-1 {
  width: 380px;
  height: 380px;
  left: -120px;
  top: -120px;
  background: linear-gradient(135deg, rgba(79, 124, 255, 0.25), rgba(47, 84, 235, 0.05));
}

.circle-2 {
  width: 420px;
  height: 420px;
  right: -160px;
  bottom: -160px;
  background: linear-gradient(135deg, rgba(19, 180, 151, 0.2), rgba(19, 180, 151, 0.02));
}

.circle-3 {
  width: 180px;
  height: 180px;
  right: 18%;
  top: 8%;
  background: rgba(255, 255, 255, 0.6);
  border: 1px solid rgba(79, 124, 255, 0.12);
}

.login-card {
  position: relative;
  z-index: 1;
  display: flex;
  width: 920px;
  max-width: 100%;
  min-height: 560px;
  background: #fff;
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 20px 60px rgba(31, 45, 120, 0.18);
}

.login-brand {
  width: 44%;
  padding: 44px 36px;
  color: #fff;
  display: flex;
  flex-direction: column;
  background: linear-gradient(160deg, #4f7cff 0%, #2f54eb 55%, #1e3bbf 100%);
}

.brand-logo {
  width: 56px;
  height: 56px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.18);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 22px;
}

.brand-title {
  font-size: 26px;
  font-weight: 700;
  margin: 0 0 8px;
  letter-spacing: 1px;
}

.brand-subtitle {
  font-size: 13px;
  opacity: 0.8;
  margin: 0 0 36px;
  letter-spacing: 0.5px;
}

.brand-features {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.brand-features li {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  opacity: 0.95;
}

.brand-features .el-icon {
  font-size: 18px;
}

.login-form-panel {
  flex: 1;
  padding: 48px 44px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.mobile-brand {
  display: none;
  align-items: center;
  gap: 8px;
  color: #2f54eb;
  font-weight: 700;
  font-size: 18px;
  margin-bottom: 20px;
}

.form-title {
  font-size: 24px;
  font-weight: 700;
  margin: 0 0 6px;
  color: #1f2937;
}

.form-subtitle {
  color: #9ca3af;
  font-size: 13px;
  margin: 0 0 28px;
}

.login-form-panel :deep(.el-form-item) {
  margin-bottom: 20px;
}

.login-btn {
  width: 100%;
  height: 44px;
  font-size: 16px;
  border-radius: 10px;
  margin-top: 4px;
  border: none;
  background: linear-gradient(90deg, #4f7cff, #2f54eb);
}

.login-btn:hover {
  opacity: 0.92;
}

.demo-box {
  margin-top: 26px;
  padding: 14px 16px;
  background: #f5f8ff;
  border: 1px dashed #c9d8ff;
  border-radius: 10px;
}

.demo-title {
  font-size: 12px;
  color: #6b7a99;
  margin-bottom: 10px;
}

.demo-accounts {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.demo-accounts .el-button {
  margin: 0;
}

.login-footer {
  position: relative;
  z-index: 1;
  margin-top: 22px;
  color: #94a3b8;
  font-size: 12px;
}

@media (max-width: 860px) {
  .login-brand {
    display: none;
  }

  .mobile-brand {
    display: flex;
  }

  .login-form-panel {
    padding: 36px 28px;
  }

  .login-card {
    min-height: auto;
  }
}
</style>
