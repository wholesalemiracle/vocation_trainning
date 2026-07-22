<template>
  <div class="home">
    <header class="navbar">
      <div class="nav-left">
        <h1>智慧商务AI助手</h1>
        <nav class="nav-links">
          <router-link to="/">商务数据</router-link>
          <router-link to="/chat">AI对话</router-link>
          <router-link to="/knowledge">知识库</router-link>
        </nav>
      </div>
      <div class="nav-right">
        <span class="user-info" v-if="userStore.user">
          欢迎，{{ userStore.user.username }}
        </span>
        <button class="btn btn-sm" @click="handleLogout">退出</button>
      </div>
    </header>

    <main>
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user.js'

const router = useRouter()
const userStore = useUserStore()

onMounted(() => {
  userStore.fetchUser()
})

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.home {
  min-height: 100vh;
  background: #f0f2f5;
}
.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 24px;
  height: 56px;
  background: #fff;
  box-shadow: 0 1px 4px rgba(0,0,0,0.1);
}
.nav-left {
  display: flex;
  align-items: center;
  gap: 24px;
}
.nav-left h1 {
  font-size: 18px;
  color: #2c3e50;
  margin: 0;
}
.nav-links {
  display: flex;
  gap: 4px;
}
.nav-links a {
  padding: 6px 14px;
  text-decoration: none;
  color: #666;
  border-radius: 6px;
  font-size: 14px;
}
.nav-links a:hover { background: #f0f2f5; color: #333; }
.nav-links a.router-link-active {
  background: #e8f5e9;
  color: #2e7d32;
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 12px;
}
.user-info { color: #666; font-size: 14px; }
.btn {
  padding: 6px 16px;
  border: 1px solid #ddd;
  border-radius: 6px;
  background: #fff;
  cursor: pointer;
  font-size: 14px;
}
.btn:hover { border-color: #aaa; }
.btn-sm { padding: 4px 10px; font-size: 13px; }
</style>
