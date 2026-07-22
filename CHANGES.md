# 项目修改说明

## 修改日期

2026-07-18

---

## 修改概览

| 文件 | 改动类型 | 说明 |
|---|---|---|
| `schemas.py` | 小修 | 修复 Python 3.7 兼容性问题 |
| `routers/business_class.py` | 重写 | 接入 Pydantic 模型，替换 raw dict |
| `frontend/src/App.vue` | 修改 | 引入 BusinessList 替换默认页面 |
| `frontend/src/components/BusinessList.vue` | 重写 | 从只读列表升级为完整 CRUD 测试页 |
| `frontend/package.json` | 新增依赖 | 安装 axios |

---

## 1. schemas.py — 修复 Python 3.7 兼容性

### 改了什么

```python
# 第一个 from typing import 补上 List
from typing import Optional, List  # 原来是 from typing import Optional

# 修复 list[X] 语法（Python 3.9 才支持）
items: List[BusinessResponse]  # 原来是 items: list[BusinessResponse]
```

### 为什么

项目运行在 Python 3.7.3，`list[X]` 语法需要 Python 3.9+。不改的话直接报 `TypeError: 'type' object is not subscriptable`，整个文件无法导入。

---

## 2. routers/business_class.py — 接入 schemas.py 的 Pydantic 模型

### 改了什么

**路由前缀对齐**
```python
# 原来
prefix="/business_class"

# 改为
prefix="/business"
```

**请求体从 dict 换为 Pydantic 模型**
```python
# 原来——没有任何校验
@router.post("/")
def create_business(item: dict):
    new_item = {"id": current_id, **item}  # 不管传什么字段都照单全收

# 改为——Pydantic 自动校验类型、长度、正则
@router.post("/", response_model=BusinessDataResponse)
def create_business(item: BusinessDataCreate):
    new_item = {
        "id": current_id,
        "title": item.title,
        "content": item.content,
        "amount": item.amount,
        "status": item.status,
        "owner_id": item.owner_id,
        ...
    }
```

**更新接口从 stub 改为可用**
```python
# 原来——update_business_Annotated 里只有 pass，后面的 update_business 根本没被路由装饰
@router.put("/{item_id}")
def update_business_Annotated(...):
    pass  # ← 什么都不做

def update_business(item_id, item):  # ← 这个没有 @router 装饰，永远不会被调用
    ...

# 改为——一个正常工作的函数，用 model_dump(exclude_unset=True) 只更新传了的字段
@router.put("/{item_id}", response_model=BusinessDataResponse)
def update_business(item_id: int, item: BusinessDataUpdate):
    update_data = item.model_dump(exclude_unset=True)
    business_db[i] = {**existing, **update_data, "updated_at": _now()}
```

**所有路由加上 response_model**
```python
@router.get("/", response_model=BusinessDataListResponse)   # 原来是 @router.get("/")
@router.get("/{item_id}", response_model=BusinessDataResponse)
@router.post("/", response_model=BusinessDataResponse)
@router.put("/{item_id}", response_model=BusinessDataResponse)
```

**模拟数据补上缺失字段**
```python
# 原来缺少 owner_id 和 updated_at
# 补上后与 BusinessDataResponse 结构一致
{
    "id": 1,
    "title": "...",
    ...
    "owner_id": 1,        # 新增
    "updated_at": None,   # 新增
}
```

**移除多余内容**
- 删掉 `from openai.resources.conversations import items`（不属于本项目）
- 删掉 `update_business_Annotated` 那个只有 `pass` 的占位函数

### 为什么

之前 `schemas.py` 写了完整的 Pydantic 模型但没有任何地方用。路由用 `dict` 意味着：
- 无类型校验：前端传 `{"title": 123}` 也能通过
- 无字段过滤：前端多传字段会直接入库
- 无文档生成：Swagger 看不到请求体结构
- 无默认值：每个字段都要手动处理

接入 Pydantic 后以上问题全部解决。

---

## 3. App.vue — 替换默认页面

### 改了什么

```html
<!-- 原来 -->
<script setup>
import HelloWorld from './components/HelloWorld.vue'
</script>
<template>
  <HelloWorld />
</template>

<!-- 改为 -->
<script setup>
import BusinessList from './components/BusinessList.vue'
</script>
<template>
  <BusinessList />
</template>
```

### 为什么

原来显示的是 Vite 默认模板页（HelloWorld），与项目业务无关。改成 BusinessList 后直接展示商务数据管理页面。

---

## 4. BusinessList.vue — 升级为完整 CRUD 测试页

### 改了什么

原来只有"看"——一个只读列表，数据还是写死的模拟数据。

现在有完整的增删改查：

| 功能 | 实现 |
|---|---|
| **查** | 列表展示 + 搜索框 + 状态下拉筛选（前端过滤，不走网络） |
| **增** | 点击"+ 新增"→ 弹窗表单 → 调 POST API |
| **改** | 点击"编辑"→ 弹窗预填数据 → 调 PUT API（只传修改的字段） |
| **删** | 点击"删除"→ confirm 确认 → 调 DELETE API |

### 为什么

原来没法测试后端 API，只能靠 curl 或 Swagger 文档手动调试。有了完整 CRUD 页面，打开浏览器就能测所有接口。

---

## 5. 安装 axios

### 改了什么

```bash
npm install axios
```

### 为什么

`frontend/src/api/request.js` 和 `business.js` 依赖 axios 发请求，但之前 `package.json` 里没有声明这个依赖。虽然有 `node_modules` 目录，但不确定之前是怎么装的，现在显式安装确保依赖正确。

---

## 启动方式

```bash
# 终端1：启动后端
cd D:/code_expe/vocation_trainning/vocation_project
python -m uvicorn main:app --host 127.0.0.1 --port 8000

# 终端2：启动前端
cd D:/code_expe/vocation_trainning/vocation_project/frontend
npm run dev
```

浏览器打开 `http://localhost:5173`，即可在页面上测试所有 CRUD 操作。
