# backend/config.py - 阿里云百炼 DashScope 配置
# 使用说明：将 DASHSCOPE_API_KEY 替换为你的百炼 API Key
# 获取地址：https://bailian.console.aliyun.com/

DASHSCOPE_API_KEY = "api-key"

# 模型配置
LLM_MODEL = "qwen-plus"         # 大模型：qwen-turbo(便宜) / qwen-plus(均衡) / qwen-max(最强)
EMBEDDING_MODEL = "text-embedding-v3"  # 文本向量化模型
CHROMA_PERSIST_DIR = "./chroma_db"     # 向量数据库本地存储目录
