<template>
  <div class="manage-panel">
    <div class="toolbar">
      <el-form :inline="true" @submit.prevent>
        <el-form-item label="角色">
          <el-select v-model="query.role" placeholder="全部角色" clearable style="width: 140px" @change="handleSearch">
            <el-option label="管理员" value="ADMIN" />
            <el-option label="教师" value="TEACHER" />
            <el-option label="学生" value="STUDENT" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="query.status" placeholder="全部状态" clearable style="width: 130px" @change="handleSearch">
            <el-option label="启用" :value="1" />
            <el-option label="禁用" :value="0" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键字">
          <el-input
            v-model="query.keyword"
            placeholder="账号 / 姓名"
            clearable
            style="width: 190px"
            @keyup.enter="handleSearch"
            @clear="handleSearch"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :icon="Search" :loading="loading" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-button type="primary" :icon="Plus" @click="openCreate">新增用户</el-button>
    </div>

    <el-table v-loading="loading" :data="rows" border stripe empty-text="暂无用户数据">
      <el-table-column prop="id" label="ID" width="64" align="center" />
      <el-table-column prop="username" label="账号" width="140" />
      <el-table-column prop="realName" label="姓名" width="110" />
      <el-table-column label="角色" width="90" align="center">
        <template #default="{ row }">
          <el-tag :type="roleTagType(row.role)" effect="light" size="small">{{ roleLabel(row.role) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="性别" width="70" align="center">
        <template #default="{ row }">{{ GENDER_LABELS[row.gender] || '—' }}</template>
      </el-table-column>
      <el-table-column label="手机号" min-width="130">
        <template #default="{ row }">{{ row.phone || '—' }}</template>
      </el-table-column>
      <el-table-column label="邮箱" min-width="190" show-overflow-tooltip>
        <template #default="{ row }">{{ row.email || '—' }}</template>
      </el-table-column>
      <el-table-column label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'info'" effect="light" size="small">
            {{ row.status === 1 ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="最后登录" width="170">
        <template #default="{ row }">{{ formatDateTime(row.lastLoginTime) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="240" align="center" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" :icon="Edit" @click="openEdit(row)">编辑</el-button>
          <el-button link type="warning" :icon="Key" @click="handleResetPassword(row)">重置密码</el-button>
          <el-button link :type="row.status === 1 ? 'danger' : 'success'" @click="handleToggleStatus(row)">
            {{ row.status === 1 ? '禁用' : '启用' }}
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
        layout="total, sizes, prev, pager, next"
        background
        @current-change="loadData"
        @size-change="handleSizeChange"
      />
    </div>

    <!-- 新增用户 -->
    <el-dialog v-model="createVisible" title="新增用户" width="660px" destroy-on-close>
      <el-form ref="createFormRef" :model="createForm" :rules="createRules" label-width="96px">
        <el-form-item label="角色" prop="role">
          <el-radio-group v-model="createForm.role">
            <el-radio-button value="STUDENT">学生</el-radio-button>
            <el-radio-button value="TEACHER">教师</el-radio-button>
            <el-radio-button value="ADMIN">管理员</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="登录账号" prop="username">
              <el-input v-model="createForm.username" maxlength="50" placeholder="学号 / 工号 / 账号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="姓名" prop="realName">
              <el-input v-model="createForm.realName" maxlength="50" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="初始密码">
              <el-input v-model="createForm.password" maxlength="50" placeholder="为空默认 123456" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="性别">
              <el-select v-model="createForm.gender" style="width: 100%">
                <el-option label="男" :value="1" />
                <el-option label="女" :value="2" />
                <el-option label="未知" :value="0" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="手机号">
              <el-input v-model="createForm.phone" maxlength="20" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="邮箱">
              <el-input v-model="createForm.email" maxlength="100" />
            </el-form-item>
          </el-col>

          <template v-if="createForm.role === 'TEACHER'">
            <el-col :span="12">
              <el-form-item label="教师工号">
                <el-input v-model="createForm.teacherNo" maxlength="20" placeholder="为空默认同账号" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="所属学院" required>
                <el-select v-model="createForm.collegeId" placeholder="请选择学院" style="width: 100%">
                  <el-option v-for="c in options.colleges" :key="c.id" :label="c.name" :value="c.id" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="职称">
                <el-input v-model="createForm.title" maxlength="30" placeholder="如 讲师 / 副教授" />
              </el-form-item>
            </el-col>
          </template>

          <template v-if="createForm.role === 'STUDENT'">
            <el-col :span="12">
              <el-form-item label="学号">
                <el-input v-model="createForm.studentNo" maxlength="20" placeholder="为空默认同账号" />
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="所属班级" required>
                <el-select
                  v-model="createForm.classId"
                  filterable
                  placeholder="请选择班级"
                  style="width: 100%"
                  @change="handleStudentClassChange"
                >
                  <el-option v-for="c in options.classes" :key="c.id" :label="c.name" :value="c.id" />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="入学年份">
                <el-input-number v-model="createForm.enrollYear" :min="2000" :max="2100" style="width: 100%" />
              </el-form-item>
            </el-col>
          </template>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="createVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleCreate">保存</el-button>
      </template>
    </el-dialog>

    <!-- 编辑用户 -->
    <el-dialog v-model="editVisible" title="编辑用户" width="480px" destroy-on-close>
      <el-form ref="editFormRef" :model="editForm" :rules="editRules" label-width="80px">
        <el-form-item label="账号">
          <el-input :model-value="editForm.username" disabled />
        </el-form-item>
        <el-form-item label="角色">
          <el-input :model-value="roleLabel(editForm.role)" disabled />
        </el-form-item>
        <el-form-item label="姓名" prop="realName">
          <el-input v-model="editForm.realName" maxlength="50" />
        </el-form-item>
        <el-form-item label="性别">
          <el-select v-model="editForm.gender" style="width: 100%">
            <el-option label="男" :value="1" />
            <el-option label="女" :value="2" />
            <el-option label="未知" :value="0" />
          </el-select>
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="editForm.phone" maxlength="20" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="editForm.email" maxlength="100" />
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="editForm.status">
            <el-radio :value="1">启用</el-radio>
            <el-radio :value="0">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleEditSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Edit, Key, Plus, Search } from '@element-plus/icons-vue'
import { createUser, getUserPage, resetUserPassword, updateUser } from '@/api/basic'
import { GENDER_LABELS, formatDateTime, roleLabel, roleTagType } from '@/utils/dict'
import { useUserStore } from '@/stores/user'

const props = defineProps({
  options: { type: Object, default: () => ({ colleges: [], classes: [] }) }
})
const emit = defineEmits(['refresh-options'])
const userStore = useUserStore()

const query = reactive({ pageNum: 1, pageSize: 10, role: '', status: '', keyword: '' })
const rows = ref([])
const total = ref(0)
const loading = ref(false)
const saving = ref(false)

const createVisible = ref(false)
const createFormRef = ref()
const editVisible = ref(false)
const editFormRef = ref()

function defaultCreateForm() {
  return {
    role: 'STUDENT',
    username: '',
    realName: '',
    password: '',
    gender: 1,
    phone: '',
    email: '',
    teacherNo: '',
    collegeId: null,
    title: '',
    studentNo: '',
    classId: null,
    enrollYear: new Date().getFullYear()
  }
}

const createForm = reactive(defaultCreateForm())
const createRules = {
  username: [{ required: true, message: '请输入登录账号', trigger: 'blur' }],
  realName: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }]
}

const editForm = reactive({
  id: null,
  username: '',
  role: '',
  realName: '',
  gender: 1,
  phone: '',
  email: '',
  status: 1
})
const editRules = {
  realName: [{ required: true, message: '请输入姓名', trigger: 'blur' }]
}

function buildParams() {
  const params = { pageNum: query.pageNum, pageSize: query.pageSize }
  if (query.role) params.role = query.role
  if (query.status !== '' && query.status !== null && query.status !== undefined) params.status = query.status
  if (query.keyword && query.keyword.trim()) params.keyword = query.keyword.trim()
  return params
}

async function loadData() {
  loading.value = true
  try {
    const data = await getUserPage(buildParams())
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
  query.role = ''
  query.status = ''
  query.keyword = ''
  query.pageNum = 1
  loadData()
}

function handleSizeChange() {
  query.pageNum = 1
  loadData()
}

function openCreate() {
  Object.assign(createForm, defaultCreateForm())
  createVisible.value = true
}

function handleStudentClassChange(classId) {
  const clazz = props.options.classes?.find((c) => c.id === classId)
  if (clazz?.gradeYear) {
    createForm.enrollYear = clazz.gradeYear
  }
}

async function handleCreate() {
  const valid = await createFormRef.value.validate().catch(() => false)
  if (!valid) return
  if (createForm.role === 'TEACHER' && !createForm.collegeId) {
    ElMessage.warning('请选择教师所属学院')
    return
  }
  if (createForm.role === 'STUDENT' && !createForm.classId) {
    ElMessage.warning('请选择学生所属班级')
    return
  }
  saving.value = true
  try {
    const payload = {
      username: createForm.username.trim(),
      password: createForm.password || null,
      realName: createForm.realName.trim(),
      role: createForm.role,
      gender: createForm.gender,
      phone: createForm.phone || null,
      email: createForm.email || null,
      teacherNo: createForm.role === 'TEACHER' ? (createForm.teacherNo || null) : null,
      collegeId: createForm.role === 'TEACHER' ? createForm.collegeId : null,
      title: createForm.role === 'TEACHER' ? (createForm.title || null) : null,
      studentNo: createForm.role === 'STUDENT' ? (createForm.studentNo || null) : null,
      classId: createForm.role === 'STUDENT' ? createForm.classId : null,
      enrollYear: createForm.role === 'STUDENT' ? createForm.enrollYear : null
    }
    await createUser(payload)
    ElMessage.success(createForm.password ? '新增用户成功' : '新增用户成功，初始密码为 123456')
    createVisible.value = false
    emit('refresh-options')
    await loadData()
  } finally {
    saving.value = false
  }
}

function openEdit(row) {
  Object.assign(editForm, {
    id: row.id,
    username: row.username,
    role: row.role,
    realName: row.realName,
    gender: row.gender ?? 0,
    phone: row.phone || '',
    email: row.email || '',
    status: row.status
  })
  editVisible.value = true
}

async function handleEditSave() {
  const valid = await editFormRef.value.validate().catch(() => false)
  if (!valid) return
  if (editForm.id === userStore.userInfo?.id && editForm.status !== 1) {
    ElMessage.warning('不能禁用当前登录账号')
    return
  }
  saving.value = true
  try {
    await updateUser(editForm.id, {
      realName: editForm.realName.trim(),
      gender: editForm.gender,
      phone: editForm.phone || null,
      email: editForm.email || null,
      status: editForm.status
    })
    ElMessage.success('修改用户成功')
    editVisible.value = false
    await loadData()
  } finally {
    saving.value = false
  }
}

async function handleResetPassword(row) {
  try {
    await ElMessageBox.confirm(
      `确定将用户「${row.realName}（${row.username}）」的密码重置为 123456 吗？`,
      '重置密码',
      { type: 'warning', confirmButtonText: '重置', cancelButtonText: '取消' }
    )
  } catch (e) {
    return
  }
  await resetUserPassword(row.id)
  ElMessage.success('密码已重置为 123456')
}

async function handleToggleStatus(row) {
  const targetStatus = row.status === 1 ? 0 : 1
  if (targetStatus === 0 && row.id === userStore.userInfo?.id) {
    ElMessage.warning('不能禁用当前登录账号')
    return
  }
  try {
    await ElMessageBox.confirm(
      targetStatus === 0
        ? `确定禁用用户「${row.realName}（${row.username}）」吗？禁用后该账号将无法登录。`
        : `确定启用用户「${row.realName}（${row.username}）」吗？`,
      '提示',
      { type: 'warning', confirmButtonText: '确定', cancelButtonText: '取消' }
    )
  } catch (e) {
    return
  }
  await updateUser(row.id, {
    realName: row.realName,
    gender: row.gender,
    phone: row.phone,
    email: row.email,
    status: targetStatus
  })
  ElMessage.success(targetStatus === 1 ? '已启用' : '已禁用')
  await loadData()
}

onMounted(loadData)
</script>
