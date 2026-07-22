// chat.js - AI 对话 API
import request from './request.js'

export const chatApi = {
  getPrompts: () => request.get('/ai/prompts'),

  // 非流式对话
  chat: (data) => request.post('/ai/chat', data),

  // 获取对话列表
  getConversations: () => request.get('/ai/conversations'),

  // 获取对话消息记录
  getMessages: (convId) => request.get(`/ai/conversations/${convId}`),

  // 流式对话（返回 fetch 以便读取 SSE stream）
  chatStream: (data) => {
    const token = localStorage.getItem('token')
    return fetch('http://localhost:8000/ai/chat/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(data),
    })
  },
}
