// knowledge.js - 知识库 API
import request from './request.js'

export const knowledgeApi = {
  upload: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    const token = localStorage.getItem('token')
    return fetch('http://localhost:8000/knowledge/upload', {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` },
      body: formData,
    }).then(res => res.json())
  },

  list: () => request.get('/knowledge/list'),

  delete: (docId) => request.delete(`/knowledge/${docId}`),

  search: (data) => request.post('/knowledge/search', data),
}
