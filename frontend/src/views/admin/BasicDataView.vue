<template>
  <div class="basic-data page-container">
    <el-card shadow="never" class="basic-card">
      <el-tabs v-model="activeTab">
        <el-tab-pane label="专业管理" name="major">
          <MajorManage :options="options" @refresh-options="loadOptions" />
        </el-tab-pane>
        <el-tab-pane label="班级管理" name="class" lazy>
          <ClassManage :options="options" @refresh-options="loadOptions" />
        </el-tab-pane>
        <el-tab-pane label="课程管理" name="course" lazy>
          <CourseManage :options="options" @refresh-options="loadOptions" />
        </el-tab-pane>
        <el-tab-pane label="用户管理" name="user" lazy>
          <UserManage :options="options" @refresh-options="loadOptions" />
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { getBasicOptions } from '@/api/basic'
import MajorManage from '@/views/admin/basic/MajorManage.vue'
import ClassManage from '@/views/admin/basic/ClassManage.vue'
import CourseManage from '@/views/admin/basic/CourseManage.vue'
import UserManage from '@/views/admin/basic/UserManage.vue'

const activeTab = ref('major')
const options = ref({ colleges: [], majors: [], classes: [], teachers: [] })

async function loadOptions() {
  try {
    const data = await getBasicOptions()
    options.value = {
      colleges: [],
      majors: [],
      classes: [],
      teachers: [],
      ...(data || {})
    }
  } catch (e) {
    // 错误提示由拦截器处理
  }
}

onMounted(loadOptions)
</script>

<style scoped>
.basic-card :deep(.el-tabs__header) {
  margin-bottom: 16px;
}
</style>
