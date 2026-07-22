# database.py - 数据库配置

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# SQLite 数据库文件路径
# SQLite 是嵌入式数据库，Python 标准库自带 sqlite3 模块，不需要单独安装服务器，适合学习和开发
SQLALCHEMY_DATABASE_URL = "sqlite:///./abc_business.db" #在当前目录下创建 abc_business.db 文件

# 创建数据库引擎
# 类比：建立与仓库（数据库）的连接通道
from sqlalchemy.pool import StaticPool,NullPool

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},  # SQLite默认限制：一个连接只能在一个线程使用。改为False让多个请求共享连接,允许多线程访问
#poolclass=NullPool,
    echo=True  # 可选：打印SQL语句方便调试
)

# 创建会话工厂
# Session = 一次"数据库操作会话"
# 类比：去银行办事，取号 → 办业务 → 结束
SessionLocal = sessionmaker(
    autocommit=False,  # 不自动提交，手动控制
    autoflush=False,  # 不自动刷新
    bind=engine  # 绑定到上面创建的引擎
)

# Base 是所有模型类的基类
# SQLAlchemy 通过它知道哪些类对应数据库表
Base = declarative_base()
# 这是所有数据库模型的"祖宗"。后面的 User、BusinessData 都要继承它。
# SQLAlchemy 通过 Base 知道：
# 哪些类是数据库表（继承 Base 的）
# 这些表的结构是什么（类里的 Column 定义）
# 类比：Base 就像公司的"员工档案模板"，每个员工（模型）都按这个模板填信息。


# ========== 依赖注入函数 ==========
def get_db():
    """
    获取数据库会话的依赖函数
    用于 FastAPI 的 Depends

    yield 的作用：
    1. 创建数据库连接，交给路由函数使用
    2. 路由函数执行完后，回来关闭连接

    类比：租车服务
    - yield 之前：把车钥匙给你
    - yield 之后：你用完车，我收回来
    """
    db = SessionLocal()
    try:
        yield db  # 把 db 交给调用方
    finally:
        db.close()  # 无论是否出错，最后都关闭连接
