<template>
  <div class="login-page">
    <div class="login-card">
      <h2>智慧商务AI助手平台</h2>
      <p class="subtitle">{{ isRegister ? '注册新账号' : '账号登录' }}</p>

      <form @submit.prevent="handleSubmit">
        <div class="form-group">
          <label>用户名</label>
          <input v-model="form.username" required minlength="3" placeholder="请输入用户名" />
        </div>
        <div class="form-group">
          <label>邮箱</label>
          <input v-model="form.email" type="email" placeholder="请输入邮箱" :required="isRegister" />
        </div>
        <div class="form-group">
          <label>密码</label>
          <input v-model="form.password" type="password" required minlength="6" placeholder="请输入密码" />
        </div>

        <p v-if="error" class="error-msg">{{ error }}</p>

        <button type="submit" class="btn btn-primary" :disabled="loading">
          {{ loading ? '处理中...' : (isRegister ? '注册' : '登录') }}
        </button>
      </form>

      <p class="toggle">
        {{ isRegister ? '已有账号？' : '没有账号？' }}
        <a href="#" @click.prevent="toggleMode">{{ isRegister ? '去登录' : '去注册' }}</a>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user.js'

const router = useRouter()
const userStore = useUserStore()

const isRegister = ref(false)
const loading = ref(false)
const error = ref('')
const form = reactive({
  username: '',
  email: '',
  password: '',
})

const toggleMode = () => {
  isRegister.value = !isRegister.value
  error.value = ''
}

const handleSubmit = async () => {
  loading.value = true
  error.value = ''
  try {
    if (isRegister.value) {
      await userStore.register({
        username: form.username,
        email: form.email,
        password: form.password,
      })
    } else {
      await userStore.login(form.username, form.password)
    }
    router.push('/')
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: #f0f2f5;
}
.login-card {
  background: #fff;
  padding: 40px;
  border-radius: 10px;
  box-shadow: 0 2px 16px rgba(0,0,0,0.1);
  width: 400px;
}
.login-card h2 {
  text-align: center;
  color: #2c3e50;
  margin: 0 0 4px;
}
.subtitle {
  text-align: center;
  color: #999;
  margin-bottom: 24px;
  font-size: 14px;
}
.form-group {
  margin-bottom: 16px;
}
.form-group label {
  display: block;
  margin-bottom: 4px;
  color: #555;
  font-size: 14px;
}
.form-group input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  box-sizing: border-box;
}
.error-msg {
  color: #e53935;
  font-size: 14px;
  margin: 0 0 12px;
}
.btn {
  width: 100%;
  padding: 12px;
  border: none;
  border-radius: 6px;
  font-size: 16px;
  cursor: pointer;
}
.btn-primary {
  background: #42b883;
  color: #fff;
}
.btn-primary:hover { background: #38a372; }
.btn-primary:disabled { opacity: 0.6; cursor: default; }
.toggle {
  text-align: center;
  margin-top: 16px;
  font-size: 14px;
  color: #999;
}
.toggle a { color: #42b883; }
</style>
