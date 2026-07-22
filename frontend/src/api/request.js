// request.js - Axios 请求封装
// 类比：给所有外卖订单统一包装，加上餐厅 Logo 和联系方式

import axios from 'axios'

// 创建 axios 实例
const request = axios.create({
    // baseURL: 所有请求的基础地址
    // 后面联调时改成后端地址 http://localhost:8000
    baseURL: 'http://localhost:8000',  // 先空着，后面配置

    // timeout: 请求超时时间（毫秒）
    // 超过这个时间没响应，就报错
    timeout: 10000,

    // headers: 默认请求头
    headers: {
        'Content-Type': 'application/json'
    }
})

// ========== 请求拦截器 ==========
// 在请求发出去之前执行
// 类比：外卖打包前，检查一下订单信息
request.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token')
        if (token) {
            config.headers.Authorization = `Bearer ${token}`
        }
        console.log(`发送请求: ${config.method?.toUpperCase()} ${config.url}`)
        return config
    },
    (error) => {
        return Promise.reject(error)
    }
)

// ========== 响应拦截器 ==========
// 在收到响应后执行
// 类比：收到外卖后，检查一下有没有漏送
request.interceptors.response.use(
    (response) => {
        // 直接返回数据，不用每次都 response.data
        return response.data
    },
    (error) => {
        // 401 说明 token 过期/无效，清除登录态
        if (error.response?.status === 401) {
            localStorage.removeItem('token')
            localStorage.removeItem('user')
        }
        const message = error.response?.data?.detail || error.message || '请求失败'
        console.error('API 错误:', message)
        return Promise.reject(new Error(message))
    }
)
export default request