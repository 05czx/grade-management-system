<template>
  <div class="manage-panel">
    <div class="toolbar">
      <el-form :inline="true" @submit.prevent>
        <el-form-item label="所属学院">
          <el-select v-model="query.collegeId" placeholder="全部学院" clearable style="width: 170px" @change="handleSearch">
            <el-option v-for="c in options.colleges" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键字">
          <el-input
            v-model="query.keyword"
            placeholder="专业代码 / 名称"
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
      <el-button type="primary" :icon="Plus" @click="openDialog()">新增专业</el-button>
    </div>

    <el-table v-loading="loading" :data="rows" border stripe empty-text="暂无专业数据">
      <el-table-column prop="majorCode" label="专业代码" width="130" />
      <el-table-column prop="majorName" label="专业名称" min-width="200" />
      <el-table-column label="所属学院" min-width="160">
        <template #default="{ row }">{{ collegeName(row.collegeId) }}</template>
      </el-table-column>
      <el-table-column prop="duration" label="学制（年）" width="100" align="center" />
      <el-table-column label="状态" width="90" align="center">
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

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑专业' : '新增专业'" width="480px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="96px">
        <el-form-item label="专业代码" prop="majorCode">
          <el-input v-model="form.majorCode" maxlength="20" placeholder="如 080901" />
        </el-form-item>
        <el-form-item label="专业名称" prop="majorName">
          <el-input v-model="form.majorName" maxlength="100" placeholder="如 计算机科学与技术" />
        </el-form-item>
        <el-form-item label="所属学院" prop="collegeId">
          <el-select v-model="form.collegeId" placeholder="请选择学院" style="width: 100%">
            <el-option v-for="c in options.colleges" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="学制（年）" prop="duration">
          <el-input-number v-model="form.duration" :min="1" :max="8" />
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="form.status">
            <el-radio :value="1">启用</el-radio>
            <el-radio :value="0">停用</el-radio>
          </el-radio-group>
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
import { createMajor, deleteMajor, getMajorPage, updateMajor } from '@/api/basic'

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
const form = reactive({ id: null, majorCode: '', majorName: '', collegeId: null, duration: 4, status: 1 })
const rules = {
  majorCode: [{ required: true, message: '请输入专业代码', trigger: 'blur' }],
  majorName: [{ required: true, message: '请输入专业名称', trigger: 'blur' }],
  collegeId: [{ required: true, message: '请选择所属学院', trigger: 'change' }],
  duration: [{ required: true, message: '请输入学制', trigger: 'change' }]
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
    const data = await getMajorPage(buildParams())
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
      majorCode: row.majorCode,
      majorName: row.majorName,
      collegeId: row.collegeId,
      duration: row.duration,
      status: row.status
    })
  } else {
    Object.assign(form, { id: null, majorCode: '', majorName: '', collegeId: null, duration: 4, status: 1 })
  }
  dialogVisible.value = true
}

async function handleSave() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  saving.value = true
  try {
    const payload = {
      majorCode: form.majorCode.trim(),
      majorName: form.majorName.trim(),
      collegeId: form.collegeId,
      duration: form.duration,
      status: form.status
    }
    if (form.id) {
      await updateMajor(form.id, payload)
      ElMessage.success('修改专业成功')
    } else {
      await createMajor(payload)
      ElMessage.success('新增专业成功')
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
      `确定删除专业「${row.majorName}」吗？若该专业下存在班级将无法删除。`,
      '删除确认',
      { type: 'warning', confirmButtonText: '删除', cancelButtonText: '取消' }
    )
  } catch (e) {
    return
  }
  await deleteMajor(row.id)
  ElMessage.success('删除成功')
  if (rows.value.length === 1 && query.pageNum > 1) {
    query.pageNum -= 1
  }
  emit('refresh-options')
  await loadData()
}

onMounted(loadData)
</script>
