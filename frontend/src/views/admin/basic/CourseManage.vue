<template>
  <div class="manage-panel">
    <div class="toolbar">
      <el-form :inline="true" @submit.prevent>
        <el-form-item label="开课学院">
          <el-select v-model="query.collegeId" placeholder="全部学院" clearable style="width: 170px" @change="handleSearch">
            <el-option v-for="c in options.colleges" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键字">
          <el-input
            v-model="query.keyword"
            placeholder="课程编号 / 名称"
            clearable
            style="width: 200px"
            @keyup.enter="handleSearch"
            @clear="handleSearch"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Search" :loading="loading" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-button type="primary" :icon="Plus" @click="openDialog()">新增课程</el-button>
    </div>

    <el-table v-loading="loading" :data="rows" border stripe empty-text="暂无课程数据">
      <el-table-column prop="courseCode" label="课程编号" width="100" />
      <el-table-column prop="courseName" label="课程名称" min-width="180" />
      <el-table-column label="开课学院" min-width="160">
        <template #default="{ row }">{{ collegeName(row.collegeId) }}</template>
      </el-table-column>
      <el-table-column label="性质" width="80" align="center">
        <template #default="{ row }">
          <el-tag size="small" :type="row.courseType === 1 ? 'danger' : 'success'" effect="light">
            {{ COURSE_TYPE_LABELS[row.courseType] || '—' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="credit" label="学分" width="70" align="center" />
      <el-table-column prop="totalHours" label="总学时" width="80" align="center" />
      <el-table-column label="考核方式" width="90" align="center">
        <template #default="{ row }">{{ ASSESSMENT_TYPE_LABELS[row.assessmentType] || '—' }}</template>
      </el-table-column>
      <el-table-column label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'info'" effect="light">{{ row.status === 1 ? '启用' : '停用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="160" align="center" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" :icon="Edit" @click="openDialog(row)">编辑</el-button>
          <el-button link type="danger" :icon="Delete" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pager">
      <el-pagination
        v-model:current-page="query.pageNum"
        v-model:page-size="query.pageSize"
        :total="total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        background
        @current-change="loadData"
        @size-change="handleSizeChange"
      />
    </div>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑课程' : '新增课程'" width="600px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="96px">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="课程编号" prop="courseCode">
              <el-input v-model="form.courseCode" maxlength="20" placeholder="如 C001" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="课程名称" prop="courseName">
              <el-input v-model="form.courseName" maxlength="100" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="开课学院" prop="collegeId">
              <el-select v-model="form.collegeId" placeholder="请选择学院" style="width: 100%">
                <el-option v-for="c in options.colleges" :key="c.id" :label="c.name" :value="c.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="课程性质" prop="courseType">
              <el-radio-group v-model="form.courseType">
                <el-radio :value="1">必修</el-radio>
                <el-radio :value="2">选修</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="学分" prop="credit">
              <el-input-number v-model="form.credit" :min="0.5" :max="30" :step="0.5" :precision="1" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="总学时" prop="totalHours">
              <el-input-number v-model="form.totalHours" :min="0" :max="500" :step="8" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="考核方式" prop="assessmentType">
              <el-radio-group v-model="form.assessmentType">
                <el-radio :value="1">考试</el-radio>
                <el-radio :value="2">考查</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态">
              <el-radio-group v-model="form.status">
                <el-radio :value="1">启用</el-radio>
                <el-radio :value="0">停用</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="课程简介">
              <el-input v-model="form.description" type="textarea" :rows="3" maxlength="500" show-word-limit />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete, Edit, Plus, Search } from '@element-plus/icons-vue'
import { createCourse, deleteCourse, getCoursePage, updateCourse } from '@/api/basic'
import { ASSESSMENT_TYPE_LABELS, COURSE_TYPE_LABELS } from '@/utils/dict'

const props = defineProps({
  options: { type: Object, default: () => ({ colleges: [] }) }
})
const emit = defineEmits(['refresh-options'])

const query = reactive({ pageNum: 1, pageSize: 10, collegeId: '', keyword: '' })
const rows = ref([])
const total = ref(0)
const loading = ref(false)

const dialogVisible = ref(false)
const saving = ref(false)
const formRef = ref()
const form = reactive({
  id: null,
  courseCode: '',
  courseName: '',
  collegeId: null,
  courseType: 1,
  credit: 3,
  totalHours: 48,
  assessmentType: 1,
  description: '',
  status: 1
})
const rules = {
  courseCode: [{ required: true, message: '请输入课程编号', trigger: 'blur' }],
  courseName: [{ required: true, message: '请输入课程名称', trigger: 'blur' }],
  collegeId: [{ required: true, message: '请选择开课学院', trigger: 'change' }],
  courseType: [{ required: true, message: '请选择课程性质', trigger: 'change' }],
  credit: [{ required: true, message: '请输入学分', trigger: 'change' }],
  totalHours: [{ required: true, message: '请输入总学时', trigger: 'change' }],
  assessmentType: [{ required: true, message: '请选择考核方式', trigger: 'change' }]
}

function collegeName(id) {
  return props.options.colleges?.find((c) => c.id === id)?.name || '—'
}

function buildParams() {
  const params = { pageNum: query.pageNum, pageSize: query.pageSize }
  if (query.collegeId !== '' && query.collegeId !== null && query.collegeId !== undefined) params.collegeId = query.collegeId
  if (query.keyword && query.keyword.trim()) params.keyword = query.keyword.trim()
  return params
}

async function loadData() {
  loading.value = true
  try {
    const data = await getCoursePage(buildParams())
    rows.value = data?.records || []
    total.value = data?.total || 0
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  query.pageNum = 1
  loadData()
}

function handleReset() {
  query.collegeId = ''
  query.keyword = ''
  query.pageNum = 1
  loadData()
}

function handleSizeChange() {
  query.pageNum = 1
  loadData()
}

function openDialog(row) {
  if (row) {
    Object.assign(form, {
      id: row.id,
      courseCode: row.courseCode,
      courseName: row.courseName,
      collegeId: row.collegeId,
      courseType: row.courseType,
      credit: Number(row.credit),
      totalHours: row.totalHours,
      assessmentType: row.assessmentType,
      description: row.description || '',
      status: row.status
    })
  } else {
    Object.assign(form, {
      id: null,
      courseCode: '',
      courseName: '',
      collegeId: null,
      courseType: 1,
      credit: 3,
      totalHours: 48,
      assessmentType: 1,
      description: '',
      status: 1
    })
  }
  dialogVisible.value = true
}

async function handleSave() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  saving.value = true
  try {
    const payload = {
      courseCode: form.courseCode.trim(),
      courseName: form.courseName.trim(),
      collegeId: form.collegeId,
      courseType: form.courseType,
      credit: form.credit,
      totalHours: form.totalHours,
      assessmentType: form.assessmentType,
      description: form.description || null,
      status: form.status
    }
    if (form.id) {
      await updateCourse(form.id, payload)
      ElMessage.success('修改课程成功')
    } else {
      await createCourse(payload)
      ElMessage.success('新增课程成功')
    }
    dialogVisible.value = false
    emit('refresh-options')
    await loadData()
  } finally {
    saving.value = false
  }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(
      `确定删除课程「${row.courseName}」吗？若该课程已开设教学班将无法删除。`,
      '删除确认',
      { type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消' }
    )
  } catch (e) {
    return
  }
  await deleteCourse(row.id)
  ElMessage.success('删除成功')
  if (rows.value.length === 1 && query.pageNum > 1) {
    query.pageNum -= 1
  }
  emit('refresh-options')
  await loadData()
}

onMounted(loadData)
</script>
