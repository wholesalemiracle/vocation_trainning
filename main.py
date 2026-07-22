
# main.py - FastAPI 应用的入口文件

import sys
sys.path.insert(0, "D:/code_expe/vocation_trainning/vocation_project")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import pkgutil
import importlib

from backend.database import engine, Base, SessionLocal
from backend.models import User, BusinessData

app = FastAPI(
    title="智慧商务AI助手平台",
    description="为企业提供智能化商务服务的AI平台",
    version="1.0.0"
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

    # 种子数据：只有空库时才插入
    db = SessionLocal()
    try:
        if db.query(User).count() == 0:
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
            admin = User(
                username="admin",
                email="admin@abc.com",
                hashed_password=pwd_context.hash("123456"),
                is_active=True,
            )
            db.add(admin)
            db.flush()

            db.add_all([
                BusinessData(
                    title="东软集团年度采购计划",
                    content="2026年度IT设备采购预算500万",
                    amount=5000000.00,
                    status="published",
                    owner_id=admin.id,
                ),
                BusinessData(
                    title="智慧园区建设项目",
                    content="ABC智慧园区智能化改造方案",
                    amount=12000000.00,
                    status="draft",
                    owner_id=admin.id,
                ),
            ])
            db.commit()
            print("种子数据已插入")
    finally:
        db.close()
# ========== CORS 跨域配置 ==========
# 什么是 CORS？后面联调时会详细解释，先配置上
app.add_middleware(
    CORSMiddleware,
    #allow_origins=["*"],  # 允许所有来源（开发环境用，生产环境要限制）
    allow_origins=[
        "http://localhost:5173",  # Vite 默认开发服务器地址
        "http://127.0.0.1:5173"
    ],

    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


routers_dir = Path(__file__).parent / "routers"
for module_info in pkgutil.iter_modules([str(routers_dir)]):
    # 跳过 __init__.py等以“_”开头的文件
    if module_info.name.startswith("_"):
        continue
    print("导入：",module_info.name)
    # 动态导入模块
    module = importlib.import_module(f"routers.{module_info.name}")
    # 如果模块有 router 属性，就注册
    if hasattr(module, "router"):
        app.include_router(module.router)
        print(f"✅ 已注册路由: {module_info.name}")
# @app.get("/") 是"装饰器"
# 类比：在餐厅门口挂一个牌子，写上"欢迎光临（GET /）"
# 当客人（浏览器）访问 http://localhost:8000/ 时，执行下面的函数
@app.get("/")
def read_root():
    """
    根路径接口
    返回：欢迎信息
    """
    # return 返回的数据会自动转换成 JSON 格式
    # JSON 是前后端通信的"通用语言"，就像普通话
    return {
        "message": "欢迎来到智慧商务AI助手平台",
        "status": "running",
        "version": "1.0.0"
    }

# @app.get("/health") - 健康检查接口
# 类比：餐厅的自我体检，确认"我还在正常营业"
@app.get("/health")
def health_check():
    """
    健康检查接口
    用途：监控系统用这个接口判断服务是否正常
    """
    return {
        "status": "healthy",
        "service": "Smart-Business-AI-Platform"
    }

# 如果直接运行这个文件（不是被导入时）
if __name__ == "__main__":
    import uvicorn
    # 启动服务器
    # host="0.0.0.0" 表示允许任何IP访问（不只是本机）
    # port=8000 表示使用8000端口
    uvicorn.run(app, host="127.0.0.1", port=8000)