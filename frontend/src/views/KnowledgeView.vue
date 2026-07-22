<template>
  <div class="knowledge-page">
    <h2>知识库管理</h2>

    <!-- 上传区域 -->
    <div class="upload-section">
      <div
        class="drop-zone"
        @dragover.prevent
        @drop.prevent="handleDrop"
        @click="$refs.fileInput.click()"
      >
        <p v-if="!uploading">点击或拖拽文件到此处上传（支持 txt / pdf / docx）</p>
        <p v-else>上传中...</p>
      </div>
      <input ref="fileInput" type="file" accept=".txt,.pdf,.docx,.md" @change="handleFile" hidden />
      <p v-if="uploadMsg" class="upload-msg">{{ uploadMsg }}</p>
    </div>

    <!-- 文档列表 -->
    <div class="doc-section">
      <h3>已上传文档</h3>
      <table v-if="docs.length > 0">
        <thead>
          <tr><th>文件名</th><th>操作</th></tr>
        </thead>
        <tbody>
          <tr v-for="d in docs" :key="d.doc_id">
            <td>{{ d.source }}</td>
            <td><button class="btn-del" @click="handleDelete(d.doc_id)">删除</button></td>
          </tr>
        </tbody>
      </table>
      <p v-else class="empty">暂无文档，请上传</p>
    </div>

    <!-- 检索测试 -->
    <div class="search-section">
      <h3>检索测试</h3>
      <div class="search-bar">
        <input v-model="searchQuery" @keydown.enter="handleSearch" placeholder="输入问题，测试检索效果..." />
        <button @click="handleSearch">检索</button>
      </div>
      <div v-if="searchResults.length > 0" class="results">
        <div v-for="(r, i) in searchResults" :key="i" class="result-card">
          <div class="result-content">{{ r.content }}</div>
          <div class="result-meta">来源: {{ r.metadata?.source || '未知' }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { knowledgeApi } from '../api/knowledge.js'

const docs = ref([])
const uploading = ref(false)
const uploadMsg = ref('')
const searchQuery = ref('')
const searchResults = ref([])

onMounted(async () => {
  try { docs.value = await knowledgeApi.list() } catch {}
})

async function handleFile(e) {
  const file = e.target.files?.[0]
  if (!file) return
  await uploadFile(file)
  e.target.value = ''
}

async function handleDrop(e) {
  const file = e.dataTransfer?.files?.[0]
  if (file) await uploadFile(file)
}

async function uploadFile(file) {
  uploading.value = true
  uploadMsg.value = ''
  try {
    const res = await knowledgeApi.upload(file)
    uploadMsg.value = `上传成功：${res.filename}（${res.chunks} 个片段）`
    docs.value = await knowledgeApi.list()
  } catch (err) {
    uploadMsg.value = '上传失败: ' + err.message
  } finally {
    uploading.value = false
  }
}

async function handleDelete(docId) {
  try {
    await knowledgeApi.delete(docId)
    docs.value = await knowledgeApi.list()
  } catch (err) {
    alert('删除失败: ' + err.message)
  }
}

async function handleSearch() {
  if (!searchQuery.value.trim()) return
  try {
    const res = await knowledgeApi.search({ query: searchQuery.value })
    searchResults.value = res.results || []
  } catch (err) {
    alert('检索失败: ' + err.message)
  }
}
</script>

<style scoped>
.knowledge-page { max-width: 860px; margin: 0 auto; padding: 20px; }
h2, h3 { color: #2c3e50; }

.upload-section { margin-bottom: 24px; }
.drop-zone {
  border: 2px dashed #ddd; border-radius: 10px; padding: 40px;
  text-align: center; color: #999; cursor: pointer; transition: border-color .2s;
}
.drop-zone:hover { border-color: #42b883; color: #42b883; }
.upload-msg { text-align: center; color: #42b883; margin-top: 8px; font-size: 14px; }

.doc-section { margin-bottom: 24px; }
table { width: 100%; border-collapse: collapse; }
th, td { padding: 10px 12px; text-align: left; border-bottom: 1px solid #eee; font-size: 14px; }
th { color: #666; font-weight: 600; }
.btn-del { padding: 4px 12px; border: 1px solid #e53935; border-radius: 4px; background: #fff; color: #e53935; cursor: pointer; font-size: 12px; }
.btn-del:hover { background: #e53935; color: #fff; }
.empty { color: #aaa; text-align: center; padding: 20px; }

.search-section { margin-bottom: 24px; }
.search-bar { display: flex; gap: 10px; margin-bottom: 12px; }
.search-bar input { flex: 1; padding: 10px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px; }
.search-bar input:focus { outline: none; border-color: #42b883; }
.search-bar button { padding: 10px 20px; border: none; border-radius: 6px; background: #42b883; color: #fff; cursor: pointer; font-size: 14px; }
.search-bar button:hover { background: #38a372; }

.result-card {
  background: #fff; border-radius: 8px; padding: 14px; margin-bottom: 10px;
  box-shadow: 0 1px 6px rgba(0,0,0,0.06);
}
.result-content { font-size: 14px; line-height: 1.6; color: #333; margin-bottom: 6px; }
.result-meta { font-size: 12px; color: #aaa; }
</style>
