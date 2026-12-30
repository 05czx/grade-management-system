<template>
  <div class="not-found-page">
    <el-result icon="warning" title="404" sub-title="抱歉，您访问的页面不存在或已被移除">
      <template #extra>
        <el-button type="primary" @click="goHome">{{ userStore.isLoggedIn ? '返回首页' : '前往登录' }}</el-button>
      </template>
    </el-result>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

function goHome() {
  router.replace(userStore.isLoggedIn ? '/dashboard' : '/login')
}
</script>

<style scoped>
.not-found-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f3f6fb;
}
</style>
