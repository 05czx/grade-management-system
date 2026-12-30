<template>
  <div class="admin-statistics page-container">
    <!-- 筛选 -->
    <el-card shadow="never">
      <el-form :inline="true" @submit.prevent>
        <el-form-item label="专业">
          <el-select v-model="query.majorId" style="width: 170px" @change="handleMajorChange">
            <el-option label="全部专业" value="" />
            <el-option v-for="m in options.majors" :key="m.id" :label="m.name" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="班级">
          <el-select v-model="query.classId" style="width: 190px">
            <el-option label="全部班级" value="" />
            <el-option v-for="c in classOptions" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="课程">
          <el-select v-model="query.courseId" filterable style="width: 200px">
            <el-option label="全部课程" value="" />
            <el-option v-for="c in options.courses" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="学期">
          <el-select v-model="query.semesterId" style="width: 200px">
            <el-option label="全部学期" value="" />
            <el-option v-for="s in options.semesters" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Search" :loading="loading" @click="loadData">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
          <el-button :icon="Download" :loading="exporting" @click="handleExport">导出统计</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 总览指标 -->
    <div v-loading="loading" class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-value">{{ stats.totalCount }}</div>
        <div class="kpi-label">已通过成绩条数</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-value">{{ formatScore(stats.averageScore) }}</div>
        <div class="kpi-label">平均分</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-value">{{ formatScore(stats.maxScore) }}</div>
        <div class="kpi-label">最高分</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-value">{{ formatScore(stats.minScore) }}</div>
        <div class="kpi-label">最低分</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-value">{{ stats.passingRate }}%</div>
        <div class="kpi-label">及格率（&gt;=60）</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-value">{{ stats.excellentRate }}%</div>
        <div class="kpi-label">优秀率（&gt;=90）</div>
      </div>
    </div>

    <el-row :gutter="16">
      <el-col :xs="24" :lg="10">
        <el-card shadow="never">
          <template #header>
            <div class="card-header">分数段分布</div>
          </template>
          <div v-for="item in stats.distribution" :key="item.label" class="band-row">
            <span class="band-label">{{ item.label }}（{{ item.range }}）</span>
            <el-progress
              :percentage="Number(item.percent)"
              :stroke-width="12"
              :color="bandColor(item.label)"
              class="band-progress"
            />
            <span class="band-count">{{ item.count }} 条</span>
          </div>
          <el-empty v-if="!stats.distribution || stats.distribution.length === 0" description="暂无统计数据" :image-size="80" />
        </el-card>
      </el-col>
      <el-col :xs="24" :lg="14">
        <el-card shadow="never">
          <template #header>
            <div class="card-header">按教学班统计</div>
          </template>
          <el-table :data="stats.byTeachingClass" border stripe size="small" max-height="380" empty-text="暂无统计数据">
            <el-table-column prop="teachingClassName" label="教学班" min-width="170" show-overflow-tooltip />
            <el-table-column prop="courseName" label="课程" min-width="120" show-overflow-tooltip />
            <el-table-column prop="teacherName" label="教师" width="90" />
            <el-table-column prop="totalCount" label="人数" width="64" align="center" />
            <el-table-column label="平均分" width="78" align="center">
              <template #default="{ row }">{{ formatScore(row.averageScore) }}</template>
            </el-table-column>
            <el-table-column label="最高" width="70" align="center">
              <template #default="{ row }">{{ formatScore(row.maxScore) }}</template>
            </el-table-column>
            <el-table-column label="最低" width="70" align="center">
              <template #default="{ row }">{{ formatScore(row.minScore) }}</template>
            </el-table-column>
            <el-table-column label="及格率" width="82" align="center">
              <template #default="{ row }">{{ row.passingRate }}%</template>
            </el-table-column>
            <el-table-column label="优秀率" width="82" align="center">
              <template #default="{ row }">{{ row.excellentRate }}%</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Download, Search } from '@element-plus/icons-vue'
import { exportGradeStatistics, getGradeFilterOptions, getGradeStatistics } from '@/api/grade'
import { formatScore } from '@/utils/dict'
import { saveBlobResponse } from '@/utils/download'

const BAND_COLORS = {
  优秀: '#4f7cff',
  良好: '#13b497',
  中等: '#f7b731',
  及格: '#ff9f43',
  不及格: '#f56c6c'
}

function defaultStats() {
  return {
    totalCount: 0,
    averageScore: 0,
    maxScore: 0,
    minScore: 0,
    passingRate: 0,
    excellentRate: 0,
    distribution: [],
    byTeachingClass: []
  }
}

const options = reactive({ majors: [], classes: [], courses: [], semesters: [] })
const query = reactive({ majorId: '', classId: '', courseId: '', semesterId: '' })
const stats = ref(defaultStats())
const loading = ref(false)
const exporting = ref(false)

const classOptions = computed(() => {
  if (!query.majorId) return options.classes
  return options.classes.filter((c) => c.majorId === query.majorId)
})

function bandColor(label) {
  return BAND_COLORS[label] || '#4f7cff'
}

function buildParams() {
  const params = {}
  if (query.majorId !== '' && query.majorId !== null && query.majorId !== undefined) params.majorId = query.majorId
  if (query.classId !== '' && query.classId !== null && query.classId !== undefined) params.classId = query.classId
  if (query.courseId !== '' && query.courseId !== null && query.courseId !== undefined) params.courseId = query.courseId
  if (query.semesterId !== '' && query.semesterId !== null && query.semesterId !== undefined) params.semesterId = query.semesterId
  return params
}

async function loadOptions() {
  try {
    const data = await getGradeFilterOptions()
    options.majors = data?.majors || []
    options.classes = data?.classes || []
    options.courses = data?.courses || []
    options.semesters = data?.semesters || []
  } catch (e) {
    // 错误提示由拦截器处理
  }
}

async function loadData() {
  loading.value = true
  try {
    const data = await getGradeStatistics(buildParams())
    stats.value = { ...defaultStats(), ...(data || {}) }
  } finally {
    loading.value = false
  }
}

function handleMajorChange() {
  if (query.classId && !classOptions.value.some((c) => c.id === query.classId)) {
    query.classId = ''
  }
}

function handleReset() {
  query.majorId = ''
  query.classId = ''
  query.courseId = ''
  query.semesterId = ''
  loadData()
}

async function handleExport() {
  exporting.value = true
  try {
    const response = await exportGradeStatistics(buildParams())
    const date = new Date().toISOString().slice(0, 10)
    saveBlobResponse(response, `成绩统计_${date}.csv`)
    ElMessage.success('成绩统计导出成功')
  } finally {
    exporting.value = false
  }
}

onMounted(async () => {
  await loadOptions()
  await loadData()
})
</script>

<style scoped>
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 14px;
}

.kpi-card {
  padding: 16px 12px;
  background: #fff;
  border-radius: 12px;
  text-align: center;
  box-shadow: 0 2px 12px rgba(31, 45, 61, 0.06);
}

.kpi-value {
  font-size: 22px;
  font-weight: 700;
  color: #1f2937;
  line-height: 1.3;
}

.kpi-label {
  margin-top: 4px;
  font-size: 12px;
  color: #9ca3af;
}

.card-header {
  font-size: 15px;
  font-weight: 700;
  color: #1f2937;
}

.band-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.band-label {
  width: 120px;
  flex-shrink: 0;
  font-size: 13px;
  color: #4b5563;
}

.band-progress {
  flex: 1;
}

.band-count {
  width: 48px;
  flex-shrink: 0;
  text-align: right;
  font-size: 13px;
  color: #6b7280;
}
</style>
