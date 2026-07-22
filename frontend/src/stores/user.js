// stores/user.js - 用户状态管理
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '../api/auth.js'

export const useUserStore = defineStore('user', () => {
  // 从 localStorage 恢复登录态
  const savedToken = localStorage.getItem('token') || ''
  const savedUser = (() => {
    try {
      const raw = localStorage.getItem('user')
      return raw ? JSON.parse(raw) : null
    } catch {
      return null
    }
  })()

  const token = ref(savedToken)
  const user = ref(savedUser)

  const isLoggedIn = computed(() => !!token.value)

  async function login(username, password) {
    const res = await authApi.login({ username, password })
    token.value = res.access_token
    user.value = res.user
    localStorage.setItem('token', res.access_token)
    localStorage.setItem('user', JSON.stringify(res.user))
  }

  async function register(data) {
    await authApi.register(data)
    await login(data.username, data.password)
  }

  async function fetchUser() {
    if (!token.value) return
    try {
      const fresh = await authApi.getMe()
      user.value = fresh
      localStorage.setItem('user', JSON.stringify(fresh))
    } catch {
      // /me 失败说明 token 无效，直接清除登录态
      logout()
    }
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  return { token, user, isLoggedIn, login, register, fetchUser, logout }
})
