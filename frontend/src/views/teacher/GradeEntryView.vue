<template>
  <div class="teacher-entry page-container">
    <!-- 选择教学班 -->
    <el-card shadow="never" class="select-card">
      <div class="select-form-wrap">
        <el-form :inline="true" class="select-form">
          <el-form-item label="学期">
            <el-select
              v-model="semesterFilter"
              placeholder="全部学期"
              clearable
              style="width: 210px"
              @change="handleSemesterChange"
            >
              <el-option v-for="s in semesters" :key="s.id" :label="s.name" :value="s.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="教学班">
            <el-select
              v-model="selectedClassId"
              filterable
              placeholder="请选择教学班"
              style="width: 380px"
              :loading="classLoading"
              @change="loadStudents"
            >
              <el-option
                v-for="c in filteredClasses"
                :key="c.teachingClassId"
                :label="`${c.courseName} · ${c.teachingClassName} · ${c.semesterName}`"
                :value="c.teachingClassId"
              />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button :icon="Refresh" :loading="classLoading" @click="refreshAll">刷新</el-button>
          </el-form-item>
        </el-form>
      </div>

      <div v-if="selectedClass" class="class-summary">
        <div class="summary-item">
          <span class="summary-label">课程</span>
          <span class="summary-value">{{ selectedClass.courseName }}（{{ selectedClass.courseCode }}）</span>
        </div>
        <div class="summary-item">
          <span class="summary-label">学分</span>
          <span class="summary-value">{{ selectedClass.credit }}</span>
        </div>
        <div class="summary-item">
          <span class="summary-label">上课时间</span>
          <span class="summary-value">{{ selectedClass.classTime || '—' }}</span>
        </div>
        <div class="summary-item">
          <span class="summary-label">选课人数</span>
          <span class="summary-value">{{ selectedClass.studentCount }}</span>
        </div>
        <div class="summary-item">
          <span class="summary-label">待审核</span>
          <span class="summary-value warn">{{ selectedClass.pendingCount }}</span>
        </div>
        <div class="summary-item">
          <span class="summary-label">已通过</span>
          <span class="summary-value ok">{{ selectedClass.approvedCount }}</span>
        </div>
        <div class="summary-item">
          <span class="summary-label">已驳回</span>
          <span class="summary-value danger">{{ selectedClass.rejectedCount }}</span>
        </div>
      </div>
    </el-card>

    <!-- 学生成绩表格 -->
    <el-card shadow="never" class="table-card">
      <el-empty v-if="!selectedClassId" description="请先选择需要录入成绩的教学班" />

      <template v-else>
        <div class="table-toolbar">
          <div class="toolbar-left">
            <span class="table-title">学生成绩</span>
            <el-tag v-if="dirtyRows.length > 0" type="warning" effect="light" round>
              有 {{ dirtyRows.length }} 条未保存修改
            </el-tag>
          </div>
          <div class="toolbar-right">
            <el-button :disabled="dirtyRows.length === 0" @click="handleReset">重置修改</el-button>
            <el-button
              type="primary"
              :icon="Check"
              :disabled="dirtyRows.length === 0"
              :loading="saving"
              @click="handleSave"
            >
              保存更改
            </el-button>
            <el-button
              type="success"
              :icon="Promotion"
              :loading="submitting"
              :disabled="!selectedClassId"
              @click="handleSubmit"
            >
              提交审核
            </el-button>
          </div>
        </div>

        <el-alert type="info" :closable="false" show-icon class="tip-alert">
          <template #title>
            总评成绩 = 平时成绩 × 40% + 期末成绩 × 60%（输入后实时计算）；已审核通过的成绩不可修改；
            修改待审核 / 已驳回的成绩后会回到“未提交”状态，需重新提交审核。
          </template>
        </el-alert>

        <el-table
          v-loading="tableLoading"
          :data="students"
          border
          stripe
          class="grade-table"
          :row-class-name="rowClassName"
          empty-text="该教学班暂无选课学生"
        >
          <el-table-column type="index" label="#" width="52" align="center" />
          <el-table-column prop="studentNo" label="学号" width="120" />
          <el-table-column prop="studentName" label="姓名" width="100" />
          <el-table-column prop="className" label="班级" min-width="180" show-overflow-tooltip />
          <el-table-column label="平时成绩" width="152" align="center">
            <template #default="{ row }">
              <el-input-number
                v-if="isEditable(row)"
                v-model="row.usualScore"
                :min="0"
                :max="100"
                :precision="1"
                :step="0.5"
                :value-on-clear="null"
                controls-position="right"
                size="small"
                style="width: 114px"
              />
              <span v-else>{{ formatScore(row.usualScore) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="期末成绩" width="152" align="center">
            <template #default="{ row }">
              <el-input-number
                v-if="isEditable(row)"
                v-model="row.finalScore"
                :min="0"
                :max="100"
                :precision="1"
                :step="0.5"
                :value-on-clear="null"
                controls-position="right"
                size="small"
                style="width: 114px"
              />
              <span v-else>{{ formatScore(row.finalScore) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="总评成绩" width="110" align="center">
            <template #default="{ row }">
              <span class="total-score" :class="totalClass(row)">{{ formatScore(rowTotal(row)) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="96" align="center">
            <template #default="{ row }">
              <el-tag :type="auditStatusType(row.auditStatus)" effect="light" size="small">
                {{ auditStatusLabel(row.auditStatus) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="备注 / 审核意见" min-width="180" show-overflow-tooltip>
            <template #default="{ row }">
              <el-tag v-if="row.remark" size="small" type="info" effect="plain" style="margin-right: 6px">
                {{ row.remark }}
              </el-tag>
              <span v-if="row.auditRemark" class="audit-remark">{{ row.auditRemark }}</span>
              <span v-if="!row.remark && !row.auditRemark" class="muted">—</span>
            </template>
          </el-table-column>
        </el-table>
      </template>
    </el-card>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Check, Promotion, Refresh } from '@element-plus/icons-vue'
import {
  getMyTeachingClasses,
  getTeachingClassStudents,
  saveGrades,
  submitGrades
} from '@/api/grade'
import { auditStatusLabel, auditStatusType, formatScore } from '@/utils/dict'

const classList = ref([])
const classLoading = ref(false)
const selectedClassId = ref(null)
const semesterFilter = ref('')
const students = ref([])
const tableLoading = ref(false)
const saving = ref(false)
const submitting = ref(false)

const semesters = computed(() => {
  const map = new Map()
  classList.value.forEach((c) => {
    if (!map.has(c.semesterId)) {
      map.set(c.semesterId, { id: c.semesterId, name: c.semesterName })
    }
  })
  return Array.from(map.values()).sort((a, b) => b.id - a.id)
})

const filteredClasses = computed(() =>
  classList.value.filter((c) => !semesterFilter.value || c.semesterId === semesterFilter.value)
)

const selectedClass = computed(() =>
  classList.value.find((c) => c.teachingClassId === selectedClassId.value) || null
)

const dirtyRows = computed(() => students.value.filter((row) => isDirty(row)))

function toNumberOrNull(value) {
  if (value === null || value === undefined || value === '') return null
  const num = Number(value)
  return Number.isNaN(num) ? null : num
}

/** 已审核通过（2）的成绩不可修改 */
function isEditable(row) {
  return row.auditStatus !== 2
}

/** 实时计算总评：平时 × 40% + 期末 × 60%，四舍五入保留两位小数 */
function calcTotalRow(row) {
  if (row.usualScore === null || row.usualScore === undefined
    || row.finalScore === null || row.finalScore === undefined) {
    return null
  }
  return Math.round((Number(row.usualScore) * 0.4 + Number(row.finalScore) * 0.6) * 100) / 100
}

function rowTotal(row) {
  const calculated = calcTotalRow(row)
  if (calculated !== null) return calculated
  // 补考等无平时成绩的记录在只读状态下展示后端总评
  return isEditable(row) ? null : toNumberOrNull(row.totalScore)
}

function isDirty(row) {
  return row.usualScore !== row.originUsual || row.finalScore !== row.originFinal
}

function totalClass(row) {
  const total = rowTotal(row)
  if (total === null) return 'muted'
  return total < 60 ? 'fail' : 'pass'
}

function rowClassName({ row }) {
  return isDirty(row) ? 'row-dirty' : ''
}

async function loadClasses() {
  classLoading.value = true
  try {
    const data = await getMyTeachingClasses()
    classList.value = data || []
    if (selectedClassId.value && !classList.value.some((c) => c.teachingClassId === selectedClassId.value)) {
      selectedClassId.value = null
      students.value = []
    }
  } finally {
    classLoading.value = false
  }
}

async function loadStudents() {
  if (!selectedClassId.value) {
    students.value = []
    return
  }
  tableLoading.value = true
  try {
    const data = await getTeachingClassStudents(selectedClassId.value)
    students.value = (data || []).map((item) => {
      const usual = toNumberOrNull(item.usualScore)
      const finalScore = toNumberOrNull(item.finalScore)
      return {
        ...item,
        usualScore: usual,
        finalScore,
        totalScore: toNumberOrNull(item.totalScore),
        originUsual: usual,
        originFinal: finalScore
      }
    })
  } finally {
    tableLoading.value = false
  }
}

async function handleSemesterChange() {
  const exists = filteredClasses.value.some((c) => c.teachingClassId === selectedClassId.value)
  if (!exists) {
    selectedClassId.value = filteredClasses.value.length > 0 ? filteredClasses.value[0].teachingClassId : null
    await loadStudents()
  }
}

async function refreshAll() {
  if (dirtyRows.value.length > 0) {
    try {
      await ElMessageBox.confirm('刷新会丢失未保存的修改，是否继续？', '提示', {
        type: 'warning',
        confirmButtonText: '刷新',
        cancelButtonText: '取消'
      })
    } catch (e) {
      return
    }
  }
  await loadClasses()
  await loadStudents()
}

async function handleReset() {
  if (dirtyRows.value.length === 0) return
  try {
    await ElMessageBox.confirm('确定放弃所有未保存的修改吗？', '提示', {
      type: 'warning',
      confirmButtonText: '重置',
      cancelButtonText: '取消'
    })
  } catch (e) {
    return
  }
  await loadStudents()
}

async function handleSave() {
  if (dirtyRows.value.length === 0) {
    ElMessage.info('没有需要保存的修改')
    return
  }
  const incomplete = dirtyRows.value.find((row) => row.usualScore === null || row.finalScore === null)
  if (incomplete) {
    ElMessage.warning(`请完整填写 ${incomplete.studentName} 的平时成绩与期末成绩`)
    return
  }
  saving.value = true
  try {
    const grades = dirtyRows.value.map((row) => ({
      studentId: row.studentId,
      usualScore: row.usualScore,
      finalScore: row.finalScore
    }))
    await saveGrades({ teachingClassId: selectedClassId.value, grades })
    ElMessage.success(`已保存 ${grades.length} 名学生的成绩（状态：未提交）`)
    await loadClasses()
    await loadStudents()
  } finally {
    saving.value = false
  }
}

async function handleSubmit() {
  if (!selectedClassId.value) return
  if (dirtyRows.value.length > 0) {
    ElMessage.warning('存在未保存的成绩修改，请先点击“保存更改”后再提交审核')
    return
  }
  try {
    await ElMessageBox.confirm(
      '提交后该教学班未提交 / 已驳回的成绩将进入待审核状态，审核通过后成绩将被锁定，确定提交吗？',
      '提交审核',
      { type: 'warning', confirmButtonText: '确定提交', cancelButtonText: '取消' }
    )
  } catch (e) {
    return
  }
  submitting.value = true
  try {
    await submitGrades({ teachingClassId: selectedClassId.value })
    ElMessage.success('成绩已提交审核')
    await loadClasses()
    await loadStudents()
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  await loadClasses()
  if (!selectedClassId.value && filteredClasses.value.length > 0) {
    selectedClassId.value = filteredClasses.value[0].teachingClassId
    await loadStudents()
  }
})
</script>

<style scoped>
.select-form-wrap {
  display: flex;
  flex-wrap: wrap;
}

.select-form :deep(.el-form-item) {
  margin-bottom: 8px;
  margin-right: 18px;
}

.class-summary {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 26px;
  padding-top: 10px;
  border-top: 1px dashed #e5e7eb;
}

.summary-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.summary-label {
  color: #9ca3af;
}

.summary-value {
  color: #1f2937;
  font-weight: 600;
}

.summary-value.warn {
  color: #e6a23c;
}

.summary-value.ok {
  color: #67c23a;
}

.summary-value.danger {
  color: #f56c6c;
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
  align-items: center;
  gap: 10px;
}

.table-title {
  font-size: 15px;
  font-weight: 700;
  color: #1f2937;
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.tip-alert {
  margin-bottom: 12px;
  border-radius: 8px;
}

.grade-table :deep(.row-dirty td) {
  background: #fffbe6 !important;
}

.total-score {
  font-weight: 700;
  font-size: 15px;
}

.total-score.fail {
  color: #f56c6c;
}

.total-score.pass {
  color: #2f54eb;
}

.total-score.muted,
.muted {
  color: #c0c4cc;
  font-weight: 400;
}

.audit-remark {
  color: #f56c6c;
  font-size: 13px;
}

@media (max-width: 768px) {
  .table-toolbar {
    align-items: flex-start;
  }
}
</style>
