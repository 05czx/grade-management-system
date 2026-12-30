<template>
  <div class="student-grades page-container">
    <!-- 页头工具栏 -->
    <div class="page-head">
      <div>
        <h2 class="page-title">我的成绩</h2>
        <p class="page-sub">仅展示审核通过的课程成绩，GPA 采用 4.0 制并按学分加权计算</p>
      </div>
      <div class="page-actions">
        <el-select v-model="semesterId" placeholder="全部学期" style="width: 220px" @change="loadFiltered">
          <el-option label="全部学期" value="" />
          <el-option v-for="s in semesters" :key="s.id" :label="s.name" :value="s.id" />
        </el-select>
        <el-button :icon="Refresh" :loading="loading" @click="refresh">刷新</el-button>
      </div>
    </div>

    <!-- KPI 卡片 -->
    <div v-loading="loading" class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-icon blue"><el-icon :size="24"><Medal /></el-icon></div>
        <div class="kpi-info">
          <div class="kpi-value">{{ formatGpa(gpa.gpa) }}</div>
          <div class="kpi-label">平均学分绩点（GPA）</div>
        </div>
      </div>
      <div class="kpi-card">
        <div class="kpi-icon green"><el-icon :size="24"><TrendCharts /></el-icon></div>
        <div class="kpi-info">
          <div class="kpi-value">{{ formatScore(gpa.weightedAverage) }}</div>
          <div class="kpi-label">学分加权平均分</div>
        </div>
      </div>
      <div class="kpi-card">
        <div class="kpi-icon orange"><el-icon :size="24"><Reading /></el-icon></div>
        <div class="kpi-info">
          <div class="kpi-value">{{ formatScore(gpa.totalCredits) }}</div>
          <div class="kpi-label">已修学分</div>
        </div>
      </div>
      <div class="kpi-card">
        <div class="kpi-icon purple"><el-icon :size="24"><Notebook /></el-icon></div>
        <div class="kpi-info">
          <div class="kpi-value">{{ gpa.courseCount }}</div>
          <div class="kpi-label">课程门次（{{ gpa.semesterCount }} 个学期）</div>
        </div>
      </div>
    </div>

    <!-- 图表区 -->
    <div class="chart-grid">
      <el-card shadow="never" class="chart-card">
        <template #header>
          <div class="card-header">
            <span>各学期成绩趋势</span>
            <span class="card-sub">学期加权平均分 / 学期 GPA</span>
          </div>
        </template>
        <div ref="trendRef" class="chart-box"></div>
      </el-card>
      <el-card shadow="never" class="chart-card">
        <template #header>
          <div class="card-header">
            <span>成绩分布</span>
            <span class="card-sub">
              共 {{ distribution.totalCourses }} 门 · 平均 {{ formatScore(distribution.averageScore) }} 分
            </span>
          </div>
        </template>
        <div ref="distRef" class="chart-box"></div>
      </el-card>
    </div>

    <!-- 成绩单 -->
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <span>成绩单</span>
          <span class="card-sub">
            共 {{ transcript.length }} 条记录 · 最高 {{ formatScore(distribution.maxScore) }} · 最低 {{ formatScore(distribution.minScore) }}
          </span>
        </div>
      </template>

      <el-table v-loading="loading" :data="transcript" border stripe empty-text="暂无已审核通过的课程成绩">
        <el-table-column prop="semesterName" label="学期" width="180" show-overflow-tooltip />
        <el-table-column label="课程" min-width="210">
          <template #default="{ row }">
            <div class="course-name">{{ row.courseName }}</div>
            <div class="course-code">{{ row.courseCode }}</div>
          </template>
        </el-table-column>
        <el-table-column label="性质" width="76" align="center">
          <template #default="{ row }">
            <el-tag size="small" :type="row.courseType === 1 ? 'danger' : 'success'" effect="light">
              {{ COURSE_TYPE_LABELS[row.courseType] || '—' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="credit" label="学分" width="72" align="center" />
        <el-table-column label="平时" width="78" align="center">
          <template #default="{ row }">{{ formatScore(row.usualScore) }}</template>
        </el-table-column>
        <el-table-column label="期末" width="78" align="center">
          <template #default="{ row }">{{ formatScore(row.finalScore) }}</template>
        </el-table-column>
        <el-table-column label="总评" width="88" align="center">
          <template #default="{ row }">
            <span class="total-score" :class="{ fail: Number(row.totalScore) < 60 }">
              {{ formatScore(row.totalScore) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="绩点" width="78" align="center">
          <template #default="{ row }">{{ formatGpa(row.gradePoint) }}</template>
        </el-table-column>
        <el-table-column label="备注" width="88" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.remark" size="small" type="info" effect="plain">{{ row.remark }}</el-tag>
            <span v-else class="muted">—</span>
          </template>
        </el-table-column>
        <el-table-column prop="teacherName" label="授课教师" width="100" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Medal, Notebook, Reading, Refresh, TrendCharts } from '@element-plus/icons-vue'
import * as echarts from 'echarts/core'
import { LineChart, PieChart } from 'echarts/charts'
import { GridComponent, LegendComponent, TitleComponent, TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import { getDistribution, getGpa, getTranscript } from '@/api/grade'
import { COURSE_TYPE_LABELS, formatScore } from '@/utils/dict'

echarts.use([LineChart, PieChart, GridComponent, LegendComponent, TitleComponent, TooltipComponent, CanvasRenderer])

const GRADE_COLORS = ['#4f7cff', '#13b497', '#f7b731', '#ff9f43', '#f56c6c']

const loading = ref(false)
const semesterId = ref('')
const semesters = ref([])
const allGpa = ref({ gpa: 0, weightedAverage: 0, totalCredits: 0, courseCount: 0, semesters: [] })
const transcript = ref([])
const gpa = ref({ gpa: 0, weightedAverage: 0, totalCredits: 0, courseCount: 0, semesterCount: 0, semesters: [] })
const distribution = ref({ totalCourses: 0, averageScore: 0, maxScore: 0, minScore: 0, distribution: [] })

const trendRef = ref(null)
const distRef = ref(null)
let trendChart = null
let distChart = null

function toNumber(value) {
  if (value === null || value === undefined || value === '') return null
  const num = Number(value)
  return Number.isNaN(num) ? null : num
}

function formatGpa(value) {
  if (value === null || value === undefined || value === '') return '0.00'
  const num = Number(value)
  return Number.isNaN(num) ? '0.00' : num.toFixed(2)
}

/** 加载全部学期数据：用于学期选项与趋势图 */
async function loadAll() {
  const [t, g] = await Promise.all([getTranscript(), getGpa()])
  const rows = t || []
  allGpa.value = g || { gpa: 0, weightedAverage: 0, totalCredits: 0, courseCount: 0, semesters: [] }
  const map = new Map()
  rows.forEach((row) => {
    if (!map.has(row.semesterId)) {
      map.set(row.semesterId, { id: row.semesterId, name: row.semesterName, code: row.semesterCode })
    }
  })
  semesters.value = Array.from(map.values()).sort((a, b) => a.id - b.id)
}

/** 按当前学期筛选加载：成绩单、GPA 卡片与分布图 */
async function loadFiltered() {
  loading.value = true
  try {
    const params = semesterId.value ? { semesterId: semesterId.value } : {}
    const [t, g, d] = await Promise.all([getTranscript(params), getGpa(params), getDistribution(params)])
    transcript.value = t || []
    gpa.value = g || { gpa: 0, weightedAverage: 0, totalCredits: 0, courseCount: 0, semesterCount: 0, semesters: [] }
    distribution.value = d || { totalCourses: 0, averageScore: 0, maxScore: 0, minScore: 0, distribution: [] }
  } finally {
    loading.value = false
  }
  await nextTick()
  renderCharts()
}

async function refresh() {
  await loadAll()
  await loadFiltered()
  ElMessage.success('成绩数据已刷新')
}

function buildTrendOption() {
  const data = (allGpa.value.semesters || []).slice().sort((a, b) => a.semesterId - b.semesterId)
  const xData = data.map((s) => s.semesterCode || s.semesterName)
  if (xData.length === 0) {
    return {
      title: {
        text: '暂无成绩数据',
        left: 'center',
        top: 'middle',
        textStyle: { color: '#9ca3af', fontSize: 14, fontWeight: 'normal' }
      }
    }
  }
  return {
    tooltip: { trigger: 'axis' },
    legend: { data: ['学期平均分', '学期 GPA'], top: 0, right: 0, textStyle: { color: '#6b7280' } },
    grid: { left: 10, right: 16, top: 44, bottom: 8, containLabel: true },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: xData,
      axisLine: { lineStyle: { color: '#d7deea' } },
      axisLabel: { color: '#6b7280' }
    },
    yAxis: [
      {
        type: 'value',
        name: '平均分',
        min: 0,
        max: 100,
        splitLine: { lineStyle: { color: '#eef2f7' } },
        axisLabel: { color: '#6b7280' }
      },
      {
        type: 'value',
        name: 'GPA',
        min: 0,
        max: 4,
        splitLine: { show: false },
        axisLabel: { color: '#6b7280' }
      }
    ],
    series: [
      {
        name: '学期平均分',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        data: data.map((s) => toNumber(s.weightedAverage)),
        lineStyle: { width: 3, color: '#4f7cff' },
        itemStyle: { color: '#4f7cff' },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(79, 124, 255, 0.25)' },
              { offset: 1, color: 'rgba(79, 124, 255, 0.02)' }
            ]
          }
        }
      },
      {
        name: '学期 GPA',
        type: 'line',
        smooth: true,
        yAxisIndex: 1,
        symbol: 'circle',
        symbolSize: 8,
        data: data.map((s) => toNumber(s.gpa)),
        lineStyle: { width: 3, color: '#13b497' },
        itemStyle: { color: '#13b497' }
      }
    ]
  }
}

function buildDistOption() {
  const bands = distribution.value.distribution || []
  const data = bands
    .map((band, index) => ({
      name: `${band.label}（${band.range}）`,
      value: Number(band.count || 0),
      itemStyle: { color: GRADE_COLORS[index % GRADE_COLORS.length] }
    }))
    .filter((item) => item.value > 0)

  if (data.length === 0) {
    return {
      title: {
        text: '暂无成绩数据',
        left: 'center',
        top: 'middle',
        textStyle: { color: '#9ca3af', fontSize: 14, fontWeight: 'normal' }
      }
    }
  }

  return {
    tooltip: { trigger: 'item', formatter: '{b}<br/>门次：{c}（{d}%）' },
    legend: { bottom: 0, icon: 'circle', textStyle: { color: '#6b7280' } },
    series: [
      {
        type: 'pie',
        radius: ['42%', '68%'],
        center: ['50%', '46%'],
        avoidLabelOverlap: true,
        itemStyle: { borderColor: '#fff', borderWidth: 2, borderRadius: 6 },
        label: { formatter: '{b}\n{c} 门', color: '#4b5563' },
        data
      }
    ]
  }
}

function renderCharts() {
  if (!trendRef.value || !distRef.value) return
  if (!trendChart) trendChart = echarts.init(trendRef.value)
  if (!distChart) distChart = echarts.init(distRef.value)
  trendChart.setOption(buildTrendOption(), true)
  distChart.setOption(buildDistOption(), true)
}

function handleResize() {
  trendChart?.resize()
  distChart?.resize()
}

onMounted(async () => {
  window.addEventListener('resize', handleResize)
  await loadAll()
  await loadFiltered()
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  trendChart?.dispose()
  distChart?.dispose()
  trendChart = null
  distChart = null
})
</script>

<style scoped>
.page-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
}

.page-title {
  margin: 0 0 6px;
  font-size: 20px;
  font-weight: 700;
  color: #1f2937;
}

.page-sub {
  margin: 0;
  font-size: 13px;
  color: #9ca3af;
}

.page-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 16px;
}

.kpi-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px 20px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(31, 45, 61, 0.06);
}

.kpi-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  color: #fff;
}

.kpi-icon.blue {
  background: linear-gradient(135deg, #4f7cff, #2f54eb);
}

.kpi-icon.green {
  background: linear-gradient(135deg, #27c79f, #0fa585);
}

.kpi-icon.orange {
  background: linear-gradient(135deg, #ffb347, #f59e0b);
}

.kpi-icon.purple {
  background: linear-gradient(135deg, #9b8cff, #6f5bf0);
}

.kpi-value {
  font-size: 24px;
  font-weight: 700;
  color: #1f2937;
  line-height: 1.2;
}

.kpi-label {
  margin-top: 4px;
  font-size: 12px;
  color: #9ca3af;
}

.chart-grid {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 16px;
}

.chart-box {
  width: 100%;
  height: 300px;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
  font-size: 15px;
  font-weight: 700;
  color: #1f2937;
}

.card-sub {
  font-size: 12px;
  font-weight: 400;
  color: #9ca3af;
}

.course-name {
  font-weight: 600;
  color: #1f2937;
}

.course-code {
  font-size: 12px;
  color: #9ca3af;
  margin-top: 2px;
}

.total-score {
  font-weight: 700;
  color: #2f54eb;
}

.total-score.fail {
  color: #f56c6c;
}

.muted {
  color: #c0c4cc;
}

@media (max-width: 1000px) {
  .chart-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .page-actions {
    width: 100%;
  }
}
</style>
