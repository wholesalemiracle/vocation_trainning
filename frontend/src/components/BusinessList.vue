<template>
  <div class="business-list">
    <h2>商务数据管理</h2>

    <!-- 操作栏 -->
    <div class="toolbar">
      <input v-model="searchText" placeholder="搜索标题或内容..." class="search-input" />
      <select v-model="statusFilter" class="status-select">
        <option value="">全部状态</option>
        <option value="draft">草稿</option>
        <option value="published">已发布</option>
        <option value="archived">已归档</option>
      </select>
      <button class="btn btn-primary" @click="openAdd">+ 新增</button>
    </div>

    <!-- 加载 / 错误 -->
    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="error" class="error">{{ error }}</div>

    <!-- 列表 -->
    <div v-else class="list-container">
      <div v-for="item in filteredItems" :key="item.id" class="business-card">
        <div class="card-header">
          <h3>#{{ item.id }} {{ item.title }}</h3>
          <span :class="['status-tag', item.status]">{{ statusText(item.status) }}</span>
        </div>
        <p class="content">{{ item.content || '暂无内容' }}</p>
        <div class="card-footer">
          <span class="amount">¥{{ formatAmount(item.amount) }}</span>
          <span class="date">{{ formatDate(item.created_at) }}</span>
          <span class="owner">创建者ID: {{ item.owner_id }}</span>
          <div class="actions">
            <button class="btn btn-sm" @click="openEdit(item)">编辑</button>
            <button class="btn btn-sm btn-danger" @click="handleDelete(item.id)">删除</button>
          </div>
        </div>
      </div>
      <div v-if="filteredItems.length === 0" class="empty">暂无数据</div>
    </div>

    <!-- 弹窗：新增 / 编辑 -->
    <div v-if="showForm" class="modal-overlay" @click.self="closeForm">
      <div class="modal">
        <h3>{{ isEdit ? '编辑' : '新增' }}商务数据</h3>
        <form @submit.prevent="handleSubmit">
          <div class="form-group">
            <label>标题 <span class="required">*</span></label>
            <input v-model="form.title" required maxlength="200" />
          </div>
          <div class="form-group">
            <label>内容</label>
            <textarea v-model="form.content" maxlength="1000" rows="3"></textarea>
          </div>
          <div class="form-group">
            <label>金额</label>
            <input v-model.number="form.amount" type="number" min="0" step="0.01" />
          </div>
          <div class="form-group">
            <label>状态</label>
            <select v-model="form.status">
              <option value="draft">草稿</option>
              <option value="published">已发布</option>
              <option value="archived">已归档</option>
            </select>
          </div>
          <div class="form-actions">
            <button type="button" class="btn" @click="closeForm">取消</button>
            <button type="submit" class="btn btn-primary">{{ isEdit ? '保存' : '创建' }}</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { businessApi } from '../api/business.js'

const items = ref([])
const loading = ref(false)
const error = ref(null)
const searchText = ref('')
const statusFilter = ref('')

// 表单
const showForm = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const form = ref({
  title: '',
  content: '',
  amount: 0,
  status: 'draft',
})

const filteredItems = computed(() => {
  let result = items.value
  if (statusFilter.value) {
    result = result.filter(item => item.status === statusFilter.value)
  }
  if (searchText.value) {
    const kw = searchText.value.toLowerCase()
    result = result.filter(item =>
      (item.title || '').toLowerCase().includes(kw) ||
      (item.content || '').toLowerCase().includes(kw)
    )
  }
  return result
})

const statusText = (status) => {
  const map = { draft: '草稿', published: '已发布', archived: '已归档' }
  return map[status] || status
}

const formatAmount = (amount) => {
  return amount?.toLocaleString('zh-CN') || '0'
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleString('zh-CN')
}

const fetchData = async () => {
  loading.value = true
  error.value = null
  try {
    const response = await businessApi.getList()
    items.value = response.items || []
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

// 新增
const openAdd = () => {
  isEdit.value = false
  editingId.value = null
  form.value = { title: '', content: '', amount: 0, status: 'draft' }
  showForm.value = true
}

// 编辑
const openEdit = (item) => {
  isEdit.value = true
  editingId.value = item.id
  form.value = {
    title: item.title,
    content: item.content || '',
    amount: item.amount,
    status: item.status,
  }
  showForm.value = true
}

const closeForm = () => {
  showForm.value = false
}

const handleSubmit = async () => {
  try {
    if (isEdit.value) {
      await businessApi.update(editingId.value, form.value)
    } else {
      await businessApi.create(form.value)
    }
    closeForm()
    await fetchData()
  } catch (err) {
    alert('操作失败: ' + err.message)
  }
}

const handleDelete = async (id) => {
  if (!confirm('确定删除该数据？')) return
  try {
    await businessApi.delete(id)
    await fetchData()
  } catch (err) {
    alert('删除失败: ' + err.message)
  }
}

onMounted(fetchData)
</script>

<style scoped>
.business-list {
  max-width: 860px;
  margin: 0 auto;
  padding: 20px;
}
h2 { color: #2c3e50; }

.toolbar {
  display: flex;
  gap: 10px;
  margin-bottom: 16px;
}
.search-input {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
}
.status-select {
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
}

.business-card {
  background: white;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}
.card-header h3 { margin: 0; color: #2c3e50; }

.status-tag {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
}
.status-tag.draft { background: #fff3e0; color: #e65100; }
.status-tag.published { background: #e8f5e9; color: #2e7d32; }
.status-tag.archived { background: #eceff1; color: #546e7a; }

.content { color: #666; margin-bottom: 10px; }

.card-footer {
  display: flex;
  align-items: center;
  gap: 16px;
  color: #999;
  font-size: 14px;
}
.amount { color: #e53935; font-weight: bold; font-size: 16px; }
.date { flex: 1; }
.owner { color: #bbb; font-size: 12px; }
.actions { display: flex; gap: 6px; }

.btn {
  padding: 8px 16px;
  border: 1px solid #ddd;
  border-radius: 6px;
  background: #fff;
  cursor: pointer;
  font-size: 14px;
}
.btn:hover { border-color: #aaa; }
.btn-primary { background: #42b883; color: #fff; border-color: #42b883; }
.btn-primary:hover { background: #38a372; }
.btn-danger { color: #e53935; border-color: #e53935; }
.btn-danger:hover { background: #e53935; color: #fff; }
.btn-sm { padding: 4px 10px; font-size: 12px; }

.loading, .error, .empty { text-align: center; padding: 40px; color: #666; }
.error { color: #e53935; }

/* Modal */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.4);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 100;
}
.modal {
  background: #fff;
  border-radius: 10px;
  padding: 24px;
  width: 480px;
  max-width: 90vw;
  box-shadow: 0 4px 20px rgba(0,0,0,0.2);
}
.modal h3 { margin: 0 0 16px; }

.form-group { margin-bottom: 12px; }
.form-group label { display: block; margin-bottom: 4px; color: #555; font-size: 14px; }
.required { color: #e53935; }
.form-group input,
.form-group textarea,
.form-group select {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  box-sizing: border-box;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 16px;
}
</style>
