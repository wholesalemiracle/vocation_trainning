<template>
  <div class="chat-page">
    <!-- 对话历史侧边栏 -->
    <aside class="sidebar">
      <h3>对话历史</h3>
      <button class="btn-new" @click="startNewChat">+ 新对话</button>
      <div class="conv-list">
        <div
          v-for="conv in conversations"
          :key="conv.id"
          :class="['conv-item', { active: conv.id === currentConvId }]"
          @click="switchConversation(conv.id)"
        >
          {{ conv.title }}
        </div>
      </div>
    </aside>

    <!-- 聊天主区域 -->
    <div class="chat-main">
      <header class="chat-header">
        <h2>AI 智能对话助手</h2>
        <select v-model="promptKey" class="prompt-select">
          <option v-for="p in prompts" :key="p.key" :value="p.key">{{ p.name }}</option>
        </select>
      </header>

      <div class="message-list" ref="msgList">
        <div v-if="messages.length === 0" class="empty-hint">
          欢迎使用智慧商务AI助手，请输入你的问题
        </div>
        <div
          v-for="(msg, idx) in messages"
          :key="idx"
          :class="['message', msg.role]"
        >
          <div class="bubble">{{ msg.content }}</div>
        </div>
        <!-- 流式打字中的临时气泡 -->
        <div v-if="streaming" class="message assistant">
          <div class="bubble">{{ streamingText }}<span class="cursor">|</span></div>
        </div>
      </div>

      <div class="input-area">
        <input
          v-model="inputText"
          @keydown.enter="send"
          placeholder="输入你的问题..."
          :disabled="streaming"
        />
        <button @click="send" :disabled="streaming || !inputText.trim()">发送</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'
import { chatApi } from '../api/chat.js'

const prompts = ref([])
const promptKey = ref('customer_service')
const conversations = ref([])
const currentConvId = ref(null)
const messages = ref([])
const inputText = ref('')
const streaming = ref(false)
const streamingText = ref('')
const msgList = ref(null)

onMounted(async () => {
  try { prompts.value = await chatApi.getPrompts() } catch {}
  try { conversations.value = await chatApi.getConversations() } catch {}
})

function startNewChat() {
  currentConvId.value = null
  messages.value = []
}

async function switchConversation(id) {
  currentConvId.value = id
  try {
    const res = await chatApi.getMessages(id)
    messages.value = res.messages || []
  } catch {
    messages.value = []
  }
}

async function send() {
  const text = inputText.value.trim()
  if (!text || streaming.value) return
  inputText.value = ''

  // 添加用户消息到列表
  messages.value.push({ role: 'user', content: text })
  scrollToBottom()

  // 开始流式
  streaming.value = true
  streamingText.value = ''

  try {
    const response = await chatApi.chatStream({
      prompt_key: promptKey.value,
      message: text,
      conversation_id: currentConvId.value,
    })

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })

      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue
        const data = line.slice(6)
        try {
          const parsed = JSON.parse(data)
          if (parsed.done) {
            // 记录对话 ID，后续消息续在同一对话
            if (parsed.conversation_id) {
              currentConvId.value = parsed.conversation_id
            }
            continue
          }
          if (parsed.error) continue
          if (parsed.delta) {
            streamingText.value += parsed.delta
            scrollToBottom()
          }
        } catch {}
      }
    }
  } catch (err) {
    streamingText.value += '\n[请求失败: ' + err.message + ']'
  }

  // 流式结束，固化为正式消息
  if (streamingText.value) {
    messages.value.push({ role: 'assistant', content: streamingText.value })
  }
  streaming.value = false
  streamingText.value = ''

  // 刷新对话列表
  try { conversations.value = await chatApi.getConversations() } catch {}
}

function scrollToBottom() {
  nextTick(() => {
    if (msgList.value) {
      msgList.value.scrollTop = msgList.value.scrollHeight
    }
  })
}
</script>

<style scoped>
.chat-page { display: flex; height: calc(100vh - 56px); }
.sidebar {
  width: 220px; background: #fff; border-right: 1px solid #eee;
  padding: 12px; overflow-y: auto; flex-shrink: 0;
}
.sidebar h3 { font-size: 14px; color: #666; margin: 0 0 8px; }
.btn-new {
  width: 100%; padding: 6px; border: 1px solid #42b883; border-radius: 6px;
  background: #fff; color: #42b883; cursor: pointer; font-size: 13px; margin-bottom: 12px;
}
.btn-new:hover { background: #e8f5e9; }
.conv-item {
  padding: 8px 10px; border-radius: 6px; cursor: pointer; font-size: 13px;
  color: #333; margin-bottom: 2px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.conv-item:hover { background: #f5f5f5; }
.conv-item.active { background: #e8f5e9; color: #2e7d32; }

.chat-main { flex: 1; display: flex; flex-direction: column; background: #f0f2f5; }
.chat-header {
  display: flex; justify-content: space-between; align-items: center;
  padding: 12px 20px; background: #fff; border-bottom: 1px solid #eee;
}
.chat-header h2 { font-size: 16px; margin: 0; color: #2c3e50; }
.prompt-select { padding: 6px 10px; border: 1px solid #ddd; border-radius: 6px; font-size: 13px; }

.message-list { flex: 1; overflow-y: auto; padding: 20px; }
.empty-hint { text-align: center; color: #aaa; padding-top: 60px; font-size: 16px; }

.message { margin-bottom: 16px; display: flex; }
.message.user { justify-content: flex-end; }
.message.assistant { justify-content: flex-start; }
.bubble {
  max-width: 70%; padding: 10px 16px; border-radius: 12px;
  font-size: 14px; line-height: 1.6; white-space: pre-wrap; word-break: break-word;
}
.message.user .bubble { background: #42b883; color: #fff; }
.message.assistant .bubble { background: #fff; color: #333; box-shadow: 0 1px 4px rgba(0,0,0,0.06); }
.cursor { animation: blink 1s infinite; }

.input-area {
  display: flex; padding: 12px 20px; background: #fff; border-top: 1px solid #eee; gap: 10px;
}
.input-area input {
  flex: 1; padding: 10px 16px; border: 1px solid #ddd; border-radius: 8px; font-size: 14px;
}
.input-area input:focus { outline: none; border-color: #42b883; }
.input-area button {
  padding: 10px 24px; border: none; border-radius: 8px; background: #42b883; color: #fff;
  font-size: 14px; cursor: pointer;
}
.input-area button:hover { background: #38a372; }
.input-area button:disabled { opacity: 0.5; cursor: default; }

@keyframes blink { 0%,100% { opacity: 1 } 50% { opacity: 0 } }
</style>
