# init_db.py - 初始化数据库

from backend.database import engine, Base
from backend.models import User, BusinessData  # 导入模型，SQLAlchemy 才知道要创建哪些表

# 创建所有表
# Base.metadata.create_all() 会：
# 1. 扫描所有继承自 Base 的类
# 2. 根据类定义生成 CREATE TABLE SQL 语句
# 3. 执行 SQL 创建表
Base.metadata.create_all(bind=engine)

print("✅ 数据库表创建成功！")
