<template>
  <div class="admin-grades page-container">
    <!-- 筛选条件 -->
    <el-card shadow="never">
      <el-form :inline="true" class="filter-form" @submit.prevent>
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
        <el-form-item label="状态">
          <el-select v-model="query.auditStatus" style="width: 130px">
            <el-option label="全部状态" value="" />
            <el-option v-for="item in statusOptions" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="query.gradeType" style="width: 120px">
            <el-option label="全部类型" value="" />
            <el-option v-for="item in gradeTypeOptions" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键字">
          <el-input
            v-model="query.keyword"
            placeholder="学号 / 姓名"
            clearable
            style="width: 170px"
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Search" :loading="loading" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 成绩表格 -->
    <el-card shadow="never">
      <div class="table-toolbar">
        <div class="toolbar-left">
          <span class="table-title">成绩列表</span>
          <span class="table-count">共 {{ total }} 条</span>
        </div>
        <div class="toolbar-right">
          <el-button :icon="Download" :loading="exporting" @click="handleExport">导出明细</el-button>
          <el-button
            type="success"
            :disabled="selectedRows.length === 0"
            :loading="batchLoading"
            @click="batchApprove"
          >
            批量通过（{{ selectedRows.length }}）
          </el-button>
          <el-button
            type="danger"
            :disabled="selectedRows.length === 0"
            :loading="batchLoading"
            @click="batchReject"
          >
            批量驳回
          </el-button>
        </div>
      </div>

      <el-table
        v-loading="loading"
        :data="tableData"
        border
        stripe
        empty-text="暂无符合条件的成绩数据"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="42" :selectable="(row) => row.auditStatus === 1" />
        <el-table-column prop="studentNo" label="学号" width="100" />
        <el-table-column prop="studentName" label="姓名" width="72" />
        <el-table-column prop="courseName" label="课程" min-width="104" show-overflow-tooltip />
        <el-table-column label="类型" width="70" align="center">
          <template #default="{ row }">
            <el-tag :type="gradeTypeTagType(row)" effect="light" size="small">{{ gradeTypeLabel(row) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="平时" width="62" align="center">
          <template #default="{ row }">{{ formatScore(row.usualScore) }}</template>
        </el-table-column>
        <el-table-column label="期末" width="62" align="center">
          <template #default="{ row }">{{ formatScore(row.finalScore) }}</template>
        </el-table-column>
        <el-table-column label="总评" width="68" align="center">
          <template #default="{ row }">
            <span class="total-score" :class="{ fail: row.totalScore !== null && Number(row.totalScore) < 60 }">
              {{ formatScore(row.totalScore) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="74" align="center">
          <template #default="{ row }">
            <el-tag :type="auditStatusType(row.auditStatus)" effect="light" size="small">
              {{ auditStatusLabel(row.auditStatus) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="teachingClassName" label="教学班" min-width="128" show-overflow-tooltip />
        <el-table-column prop="majorName" label="专业" min-width="96" show-overflow-tooltip />
        <el-table-column label="操作" width="146" fixed="right" align="center">
          <template #default="{ row }">
            <el-button link type="primary" @click="openDetail(row)">详情</el-button>
            <el-button v-if="row.auditStatus === 1" link type="success" @click="handleApprove([row.gradeId])">
              通过
            </el-button>
            <el-button v-if="row.auditStatus === 1" link type="danger" @click="handleReject([row.gradeId])">
              驳回
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pager">
        <el-pagination
          v-model:current-page="query.pageNum"
          v-model:page-size="query.pageSize"
          :total="total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          background
          @current-change="loadData"
          @size-change="handleSizeChange"
        />
      </div>
    </el-card>

    <!-- 成绩详情弹窗 -->
    <el-dialog v-model="detailVisible" title="成绩详情" width="720px" destroy-on-close>
      <el-descriptions v-if="detailRow" :column="2" border>
        <el-descriptions-item label="学号">{{ detailRow.studentNo }}</el-descriptions-item>
        <el-descriptions-item label="姓名">{{ detailRow.studentName }}</el-descriptions-item>
        <el-descriptions-item label="专业">{{ detailRow.majorName }}</el-descriptions-item>
        <el-descriptions-item label="班级">{{ detailRow.className }}</el-descriptions-item>
        <el-descriptions-item label="课程">{{ detailRow.courseName }}（{{ detailRow.courseCode }}）</el-descriptions-item>
        <el-descriptions-item label="教学班">{{ detailRow.teachingClassName }}</el-descriptions-item>
        <el-descriptions-item label="授课教师">{{ detailRow.teacherName }}</el-descriptions-item>
        <el-descriptions-item label="学期">{{ detailRow.semesterName }}</el-descriptions-item>
        <el-descriptions-item label="平时成绩">{{ formatScore(detailRow.usualScore) }}</el-descriptions-item>
        <el-descriptions-item label="期末成绩">{{ formatScore(detailRow.finalScore) }}</el-descriptions-item>
        <el-descriptions-item label="总评成绩">
          <span class="total-score" :class="{ fail: detailRow.totalScore !== null && Number(detailRow.totalScore) < 60 }">
            {{ formatScore(detailRow.totalScore) }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="学分">{{ detailRow.credit }}</el-descriptions-item>
        <el-descriptions-item label="重修">
          {{ detailRow.isRetake === 1 ? '是' : '否' }}
        </el-descriptions-item>
        <el-descriptions-item label="审核状态">
          <el-tag :type="auditStatusType(detailRow.auditStatus)" effect="light" size="small">
            {{ auditStatusLabel(detailRow.auditStatus) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="录入教师">{{ detailRow.entryTeacherName || '—' }}</el-descriptions-item>
        <el-descriptions-item label="录入时间">{{ formatDateTime(detailRow.enteredAt) }}</el-descriptions-item>
        <el-descriptions-item label="审核人">{{ detailRow.auditorName || '—' }}</el-descriptions-item>
        <el-descriptions-item label="审核时间">{{ formatDateTime(detailRow.auditedAt) }}</el-descriptions-item>
        <el-descriptions-item label="审核意见" :span="2">{{ detailRow.auditRemark || '—' }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ detailRow.remark || '—' }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <template v-if="detailRow && detailRow.auditStatus === 1">
          <el-button type="danger" :loading="batchLoading" @click="handleReject([detailRow.gradeId])">驳回</el-button>
          <el-button type="success" :loading="batchLoading" @click="handleApprove([detailRow.gradeId])">审核通过</el-button>
        </template>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Download, Search } from '@element-plus/icons-vue'
import { auditGrades, exportGrades, getGradeFilterOptions, getGradePage } from '@/api/grade'
import { auditStatusLabel, auditStatusType, formatDateTime, formatScore } from '@/utils/dict'
import { saveBlobResponse } from '@/utils/download'

const options = reactive({ majors: [], classes: [], courses: [], semesters: [] })

const query = reactive({
  pageNum: 1,
  pageSize: 10,
  majorId: '',
  classId: '',
  courseId: '',
  semesterId: '',
  auditStatus: '',
  gradeType: '',
  keyword: ''
})

const statusOptions = [
  { value: 0, label: '未提交' },
  { value: 1, label: '待审核' },
  { value: 2, label: '已通过' },
  { value: 3, label: '已驳回' }
]

const gradeTypeOptions = [
  { value: 'normal', label: '正常' },
  { value: 'makeup', label: '补考' },
  { value: 'retake', label: '重修' },
  { value: 'deferred', label: '缓考' },
  { value: 'absent', label: '缺考' }
]

/** 成绩类型：补考 / 重修 / 缓考 / 缺考 / 作弊 / 正常 */
function gradeTypeLabel(row) {
  if (row.remark === '补考') return '补考'
  if (Number(row.isRetake) === 1 || row.remark === '重修') return '重修'
  if (row.remark) return row.remark
  return '正常'
}

function gradeTypeTagType(row) {
  const label = gradeTypeLabel(row)
  if (label === '补考') return 'warning'
  if (label === '重修') return 'danger'
  if (label === '正常') return 'info'
  return 'primary'
}

const tableData = ref([])
const total = ref(0)
const loading = ref(false)
const batchLoading = ref(false)
const exporting = ref(false)
const selectedRows = ref([])
const detailVisible = ref(false)
const detailRow = ref(null)

const classOptions = computed(() => {
  if (!query.majorId) return options.classes
  return options.classes.filter((c) => c.majorId === query.majorId)
})

function buildFilterParams() {
  const params = {}
  if (query.majorId !== '' && query.majorId !== null && query.majorId !== undefined) params.majorId = query.majorId
  if (query.classId !== '' && query.classId !== null && query.classId !== undefined) params.classId = query.classId
  if (query.courseId !== '' && query.courseId !== null && query.courseId !== undefined) params.courseId = query.courseId
  if (query.semesterId !== '' && query.semesterId !== null && query.semesterId !== undefined) params.semesterId = query.semesterId
  if (query.auditStatus !== '' && query.auditStatus !== null && query.auditStatus !== undefined) {
    params.auditStatus = query.auditStatus
  }
  if (query.gradeType !== '' && query.gradeType !== null && query.gradeType !== undefined) {
    params.gradeType = query.gradeType
  }
  const keyword = (query.keyword || '').trim()
  if (keyword) params.keyword = keyword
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
    // 错误提示已由拦截器处理
  }
}

async function loadData() {
  loading.value = true
  try {
    const data = await getGradePage({
      ...buildFilterParams(),
      pageNum: query.pageNum,
      pageSize: query.pageSize
    })
    tableData.value = data?.records || []
    total.value = data?.total || 0
  } finally {
    loading.value = false
  }
}

function handleMajorChange() {
  if (query.classId && !classOptions.value.some((c) => c.id === query.classId)) {
    query.classId = ''
  }
}

function handleSearch() {
  query.pageNum = 1
  loadData()
}

function handleReset() {
  query.majorId = ''
  query.classId = ''
  query.courseId = ''
  query.semesterId = ''
  query.auditStatus = ''
  query.gradeType = ''
  query.keyword = ''
  query.pageNum = 1
  query.pageSize = 10
  loadData()
}

function handleSizeChange() {
  query.pageNum = 1
  loadData()
}

function handleSelectionChange(rows) {
  selectedRows.value = rows
}

function openDetail(row) {
  detailRow.value = row
  detailVisible.value = true
}

async function handleApprove(gradeIds) {
  if (!gradeIds || gradeIds.length === 0) return
  try {
    await ElMessageBox.confirm(
      `确定将选中的 ${gradeIds.length} 条成绩审核通过吗？通过后成绩将被锁定，教师不可再修改。`,
      '审核通过',
      { type: 'success', confirmButtonText: '通过', cancelButtonText: '取消' }
    )
  } catch (e) {
    return
  }
  batchLoading.value = true
  try {
    await auditGrades({ gradeIds, action: 'APPROVE', remark: '审核通过' })
    ElMessage.success('审核通过成功')
    detailVisible.value = false
    await loadData()
  } finally {
    batchLoading.value = false
  }
}

async function handleReject(gradeIds) {
  if (!gradeIds || gradeIds.length === 0) return
  let remark = ''
  try {
    const result = await ElMessageBox.prompt(
      '请输入驳回原因，将反馈给录入教师（教师修改后可重新提交审核）',
      '驳回成绩',
      {
        confirmButtonText: '确认驳回',
        cancelButtonText: '取消',
        inputType: 'textarea',
        inputPlaceholder: '例如：平时成绩与考勤记录不一致，请核实后重新提交',
        inputValidator: (value) => (value && value.trim().length > 0 ? true : '驳回原因不能为空')
      }
    )
    remark = result.value.trim()
  } catch (e) {
    return
  }
  batchLoading.value = true
  try {
    await auditGrades({ gradeIds, action: 'REJECT', remark })
    ElMessage.success('已驳回，教师可修改后重新提交')
    detailVisible.value = false
    await loadData()
  } finally {
    batchLoading.value = false
  }
}

function batchApprove() {
  handleApprove(selectedRows.value.map((row) => row.gradeId))
}

function batchReject() {
  handleReject(selectedRows.value.map((row) => row.gradeId))
}

async function handleExport() {
  exporting.value = true
  try {
    const response = await exportGrades(buildFilterParams())
    const date = new Date().toISOString().slice(0, 10)
    saveBlobResponse(response, `成绩明细_${date}.csv`)
    ElMessage.success('成绩明细导出成功')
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
.filter-form :deep(.el-form-item) {
  margin-bottom: 10px;
  margin-right: 16px;
}

.table-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 12px;
}

.toolbar-left {
  display: flex;
  align-items: baseline;
  gap: 10px;
}

.table-title {
  font-size: 15px;
  font-weight: 700;
  color: #1f2937;
}

.table-count {
  font-size: 12px;
  color: #9ca3af;
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.total-score {
  font-weight: 700;
  color: #2f54eb;
}

.total-score.fail {
  color: #f56c6c;
}

.pager {
  display: flex;
  justify-content: flex-end;
  margin-top: 14px;
}
</style>
