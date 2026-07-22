# schemas.py - Pydantic 数据模型定义
# Pydantic = Python 的数据验证库
# 类比：餐厅的"食材验收标准"，确保进来的食材符合要求

from pydantic import BaseModel, Field, model_validator,ConfigDict


'''
普通盖房（不用 Pydantic）：
  你自己买砖、自己砌墙、自己检查墙直不直
  → 代码写一堆 if 判断，又臭又长

用 Pydantic 的 BaseModel 盖房：
  你只管画设计图（定义字段）
  Pydantic 自动帮你：
    ✓ 检查砖的质量（数据类型验证）
    ✓ 检查墙砌歪了没（数值范围验证）
    ✓ 自动生成验收报告（API 文档）
    ✓ 把房子打包成快递箱（JSON 序列化）
'''
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ========== 枚举类型 ==========
# 枚举 = 有限个选项，像单选题
class BusinessStatus(str, Enum):
    """
    商务数据状态枚举
    只能取这三个值之一
    """
    DRAFT = "draft"  # 草稿
    PUBLISHED = "published"  # 已发布
    ARCHIVED = "archived"  # 已归档


# ========== 基础模型 ==========
class BusinessBase(BaseModel):# ← 继承 BaseModel
    """
    商务数据基础模型
    包含所有商务数据共有的字段
    """
    # Field(...) 表示必填字段
    # ... 是 Python 的 Ellipsis，意思是"必须提供，没有默认值"
    title: str = Field(
        ...,  # 必填
        min_length=1,  # 最少1个字符
        max_length=200,  # 最多200个字符
        description="商务数据标题"  # 文档说明
    )

    content: Optional[str] = Field(
        None,  # 默认 None（可选）
        max_length=1000,
        description="详细内容"
    )

    amount: float = Field(
        0.0,  # 默认 0.0
        ge=0,  # ge = greater than or equal，必须 >= 0
        description="金额（元）"
    )

    # status 的类型是 BusinessStatus，不是普通的 str，#只能从几个固定选项里选。
    status: BusinessStatus = Field(
        BusinessStatus.DRAFT,  # 默认草稿状态
        description="数据状态"
    )

    # model_config = ConfigDict(
    #     from_attributes=True,
    #     extra="forbid",  # 禁止额外字段
    #     validate_assignment=True,  # 赋值时验证
    #     json_schema_extra={"example": {"name": "John"}}  # 自定义 Schema
    # )

# ========== 创建模型 ==========
class BusinessCreate(BusinessBase):
    """
    创建商务数据时使用的模型
    继承 BusinessBase，不需要额外字段（ID由后端生成）
    """
    pass  # pass 表示"什么都不做"，占位用


# ========== 更新模型 ==========
class BusinessUpdate(BaseModel):
    """
    更新商务数据时使用的模型
    所有字段都是可选的（只更新提供的字段）
    """
    title: Optional[str] = Field(None, min_length=1, max_length=200 )
    content: Optional[str] = Field(None, max_length=1000)
    amount: Optional[float] = Field(None, ge=0)
    status: Optional[BusinessStatus] = None
    owner_id: Optional[int] = Field(None)

    #
    # model_config = ConfigDict(
    #     from_attributes=True,
    #     extra="forbid",  # 禁止额外字段
    #     validate_assignment=True,  # 赋值时验证
    #     json_schema_extra={"example": {"name": "John"}}  # 自定义 Schema
    # )




# ========== 响应模型 ==========
class BusinessResponse(BusinessBase):
    """
    返回给前端的完整商务数据模型
    包含数据库生成的字段
    """
    id: int = Field(description="数据ID")
    created_at: datetime = Field(description="创建时间")

    # # Config 类用于配置 Pydantic 的行为
    # class Config:
    #     # from_attributes = True 表示可以从对象属性读取数据
    #     # 后面接 SQLAlchemy ORM 时需要这个配置
    #     from_attributes = True
    #
    #     # 提供示例数据，Swagger 文档会显示这个示例
    #     json_schema_extra = {
    #         "example": {
    #             "id": 1,
    #             "title": "东软集团年度采购计划",
    #             "content": "2026年度IT设备采购预算500万",
    #             "amount": 5000000.00,
    #             "status": "published",
    #             "created_at": "2026-01-15T10:00:00"
    #         }
    #     }


# ========== 列表响应模型 ==========
class BusinessListResponse(BaseModel):
    """
    商务数据列表响应
    """
    total: int = Field(description="总条数")
    #列表里的每个元素都必须是 BusinessResponse 类型。
    items: List[BusinessResponse] = Field(description="数据列表")


'''
解释BaseModel.docx：
解释class BusinessBase(BaseModel):中的BaseModel,
status: BusinessStatus = Field( BusinessStatus.DRAFT, # 默认草稿状态 description="数据状态" )中的tatus: BusinessStatus，
class BusinessListResponse(BaseModel): """ 商务数据列表响应 """ total: int = Field(description="总条数") items: list[BusinessResponse] = Field(description="数据列表")中的items:list
'''

#--add
#P39 步骤 5：更新 Pydantic 模型 backend/schemas.py
# 在 schemas.py 中添加用户相关的模型

from datetime import datetime
from typing import Optional, List


# ========== 用户模型 ==========
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$")  # 邮箱正则


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=100)


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    # model_config = ConfigDict(
    #     from_attributes=True,
    #     extra="forbid",  # 禁止额外字段
    #     validate_assignment=True,  # 赋值时验证
    #     json_schema_extra={"example": {"name": "John"}}  # 自定义 Schema
    # )

    # class Config:
    #     from_attributes = True


# ========== 商务数据模型（更新版）==========
class BusinessDataBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200 ,description="标题示例" )
    content: Optional[str] = None
    amount: float = Field(0.0, ge=0)
    status: str = Field("draft", pattern=r"^(draft|published|archived)$")
    owner_id: Optional[int] = Field(0, description="所有者ID")  # ← 改成 Optional[int]，如果没有传值，则默认为0
    #, json_schema_extra={"examples": [123]}

    model_config = ConfigDict(
        from_attributes=True,
        extra="forbid",  # 禁止额外字段
        validate_assignment=True,  # 赋值时验证

        json_schema_extra={"example": {
            "title": "示例标题",
            "content": "示例内容",
            "amount": 99.9,
            "status": "draft",
            "owner_id": 1
        }}  # 自定义 Schema
    )

class BusinessDataCreate(BusinessDataBase):
    pass


class BusinessDataUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = None
    amount: Optional[float] = Field(None, ge=0)
    status: Optional[str] = Field(None, pattern=r"^(draft|published|archived)$")
    owner_id: Optional[int] = Field(None)  # ← 改成 Optional[int]，更新时如果没有传值，则保持默认原值


class BusinessDataResponse(BusinessDataBase):
    id: int
    #owner_id: int
    owner_id: Optional[int] = None  # 有值返回 int，无值返回 null
    created_at: datetime
    updated_at: Optional[datetime] = None

    # 嵌套模型：返回时包含用户信息
    owner: Optional[UserResponse] = None

    class Config:
        from_attributes = True


class BusinessDataListResponse(BaseModel):
    total: int
    items: List[BusinessDataResponse]
