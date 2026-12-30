<template>
  <div class="manage-panel">
    <div class="toolbar">
      <el-form :inline="true" @submit.prevent>
        <el-form-item label="所属专业">
          <el-select v-model="query.majorId" placeholder="全部专业" clearable filterable style="width: 200px" @change="handleSearch">
            <el-option v-for="m in options.majors" :key="m.id" :label="m.name" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键字">
          <el-input
            v-model="query.keyword"
            placeholder="班级编号 / 名称"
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
      <el-button type="primary" :icon="Plus" @click="openDialog()">新增班级</el-button>
    </div>

    <el-table v-loading="loading" :data="rows" border stripe empty-text="暂无班级数据">
      <el-table-column prop="classCode" label="班级编号" width="120" />
      <el-table-column prop="className" label="班级名称" min-width="210" />
      <el-table-column label="所属专业" min-width="170">
        <template #default="{ row }">{{ majorName(row.majorId) }}</template>
      </el-table-column>
      <el-table-column prop="gradeYear" label="年级" width="80" align="center" />
      <el-table-column prop="classNo" label="班号" width="70" align="center" />
      <el-table-column label="班主任" min-width="120">
        <template #default="{ row }">{{ teacherName(row.headTeacherId) }}</template>
      </el-table-column>
      <el-table-column label="状态" width="90" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'info'" effect="light">{{ row.status === 1 ? '在读' : '停用' }}</el-tag>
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

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑班级' : '新增班级'" width="560px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="96px">
        <el-form-item label="班级编号" prop="classCode">
          <el-input v-model="form.classCode" maxlength="30" placeholder="如 CS2301" />
        </el-form-item>
        <el-form-item label="班级名称" prop="className">
          <el-input v-model="form.className" maxlength="100" placeholder="如 计算机科学与技术2023级1班" />
        </el-form-item>
        <el-form-item label="所属专业" prop="majorId">
          <el-select v-model="form.majorId" filterable placeholder="请选择专业" style="width: 100%">
            <el-option v-for="m in options.majors" :key="m.id" :label="m.name" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="年级" prop="gradeYear">
          <el-input-number v-model="form.gradeYear" :min="2000" :max="2100" />
          <span class="form-hint">入学年份</span>
        </el-form-item>
        <el-form-item label="班级序号" prop="classNo">
          <el-input-number v-model="form.classNo" :min="1" :max="99" />
        </el-form-item>
        <el-form-item label="班主任">
          <el-select v-model="form.headTeacherId" clearable placeholder="可选" style="width: 100%">
            <el-option
              v-for="t in options.teachers"
              :key="t.id"
              :label="`${t.name}（${t.code}）`"
              :value="t.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="form.status">
            <el-radio :value="1">在读</el-radio>
            <el-radio :value="0">停用</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="2" maxlength="255" show-word-limit />
        </el-form-item>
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
import { createClass, deleteClass, getClassPage, updateClass } from '@/api/basic'

const props = defineProps({
  options: { type: Object, default: () => ({ majors: [], teachers: [] }) }
})
const emit = defineEmits(['refresh-options'])

const query = reactive({ pageNum: 1, pageSize: 10, majorId: '', keyword: '' })
const rows = ref([])
const total = ref(0)
const loading = ref(false)

const dialogVisible = ref(false)
const saving = ref(false)
const formRef = ref()
const form = reactive({
  id: null,
  classCode: '',
  className: '',
  majorId: null,
  gradeYear: 2023,
  classNo: 1,
  headTeacherId: null,
  status: 1,
  remark: ''
})
const rules = {
  classCode: [{ required: true, message: '请输入班级编号', trigger: 'blur' }],
  className: [{ required: true, message: '请输入班级名称', trigger: 'blur' }],
  majorId: [{ required: true, message: '请选择所属专业', trigger: 'change' }],
  gradeYear: [{ required: true, message: '请输入年级', trigger: 'change' }],
  classNo: [{ required: true, message: '请输入班级序号', trigger: 'change' }]
}

function majorName(id) {
  return props.options.majors?.find((m) => m.id === id)?.name || '—'
}

function teacherName(id) {
  if (!id) return '—'
  return props.options.teachers?.find((t) => t.id === id)?.name || '—'
}

function buildParams() {
  const params = { pageNum: query.pageNum, pageSize: query.pageSize }
  if (query.majorId !== '' && query.majorId !== null && query.majorId !== undefined) params.majorId = query.majorId
  if (query.keyword && query.keyword.trim()) params.keyword = query.keyword.trim()
  return params
}

async function loadData() {
  loading.value = true
  try {
    const data = await getClassPage(buildParams())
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
  query.majorId = ''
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
      classCode: row.classCode,
      className: row.className,
      majorId: row.majorId,
      gradeYear: row.gradeYear,
      classNo: row.classNo,
      headTeacherId: row.headTeacherId ?? null,
      status: row.status,
      remark: row.remark || ''
    })
  } else {
    Object.assign(form, {
      id: null,
      classCode: '',
      className: '',
      majorId: null,
      gradeYear: new Date().getFullYear(),
      classNo: 1,
      headTeacherId: null,
      status: 1,
      remark: ''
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
      classCode: form.classCode.trim(),
      className: form.className.trim(),
      majorId: form.majorId,
      gradeYear: form.gradeYear,
      classNo: form.classNo,
      headTeacherId: form.headTeacherId || null,
      status: form.status,
      remark: form.remark || null
    }
    if (form.id) {
      await updateClass(form.id, payload)
      ElMessage.success('修改班级成功')
    } else {
      await createClass(payload)
      ElMessage.success('新增班级成功')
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
      `确定删除班级「${row.className}」吗？若该班级下存在学生或被教学班引用将无法删除。`,
      '删除确认',
      { type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消' }
    )
  } catch (e) {
    return
  }
  await deleteClass(row.id)
  ElMessage.success('删除成功')
  if (rows.value.length === 1 && query.pageNum > 1) {
    query.pageNum -= 1
  }
  emit('refresh-options')
  await loadData()
}

onMounted(loadData)
</script>

<style scoped>
.form-hint {
  margin-left: 10px;
  font-size: 12px;
  color: #9ca3af;
}
</style>
