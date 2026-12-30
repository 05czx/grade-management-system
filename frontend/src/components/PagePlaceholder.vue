<template>
  <div class="placeholder-page">
    <el-card shadow="never" class="placeholder-card">
      <div class="placeholder-icon">
        <el-icon :size="42"><component :is="icon" /></el-icon>
      </div>
      <h2 class="placeholder-title">{{ title }}</h2>
      <p class="placeholder-desc">{{ description }}</p>
      <el-button type="primary" round @click="router.push('/dashboard')">返回首页</el-button>
    </el-card>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

defineProps({
  title: { type: String, required: true },
  description: {
    type: String,
    default: '该功能页面将在后续步骤中完善，敬请期待。'
  },
  icon: { type: String, default: 'Tools' }
})

const router = useRouter()
</script>

<style scoped>
.placeholder-page {
  display: flex;
  justify-content: center;
  padding-top: 40px;
}

.placeholder-card {
  width: 100%;
  max-width: 560px;
  text-align: center;
  padding: 36px 28px;
  border-radius: 16px;
}

.placeholder-icon {
  width: 84px;
  height: 84px;
  margin: 0 auto 20px;
  border-radius: 22px;
  background: linear-gradient(135deg, #eef3ff, #dbe7ff);
  color: #4f7cff;
  display: flex;
  align-items: center;
  justify-content: center;
}

.placeholder-title {
  margin: 0 0 12px;
  font-size: 20px;
  font-weight: 700;
  color: #1f2937;
}

.placeholder-desc {
  margin: 0 auto 24px;
  max-width: 420px;
  color: #6b7280;
  font-size: 14px;
  line-height: 1.8;
}
</style>
