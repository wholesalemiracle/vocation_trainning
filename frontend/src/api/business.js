// business.js - 商务数据相关的 API 调用

import request from './request.js'

// 导出业务 API 对象
export const businessApi = {
    /**
     * 获取商务数据列表
     * @param {Object} params - 查询参数 { status, search }
     */
    getList: (params = {}) => request.get('/business/', { params }),
    
    /**
     * 获取单个商务数据详情
     * @param {number} id - 数据ID
     */
    getById: (id) => request.get(`/business/${id}`),
    
    /**
     * 创建商务数据
     * @param {Object} data - 商务数据 { title, content, amount, status }
     */
    create: (data) => request.post('/business/', data),
    
    /**
     * 更新商务数据
     * @param {number} id - 数据ID
     * @param {Object} data - 更新的数据
     */
    update: (id, data) => request.put(`/business/${id}`, data),
    
    /**
     * 删除商务数据
     * @param {number} id - 数据ID
     */
    delete: (id) => request.delete(`/business/${id}`)
}
