# backend/services/rag_service.py - RAG 检索增强生成
# 文档 → 分段 → DashScope 向量化 → Chroma 存储 → 相似度检索
from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader

from backend.config import DASHSCOPE_API_KEY, EMBEDDING_MODEL, CHROMA_PERSIST_DIR

_embedding = DashScopeEmbeddings(
    model=EMBEDDING_MODEL,
    dashscope_api_key=DASHSCOPE_API_KEY,
)

_vectorstore = Chroma(
    persist_directory=CHROMA_PERSIST_DIR,
    embedding_function=_embedding,
    collection_name="business_knowledge",
)


def _get_text_loader(file_path: str):
    """根据文件后缀选择合适的 loader"""
    ext = file_path.rsplit(".", 1)[-1].lower()
    if ext == "pdf":
        from langchain_community.document_loaders import PyPDFLoader
        return PyPDFLoader(file_path)
    elif ext == "docx":
        from langchain_community.document_loaders import Docx2txtLoader
        return Docx2txtLoader(file_path)
    else:
        return TextLoader(file_path, encoding="utf-8")


def ingest_document(file_path: str, doc_id: str) -> int:
    """上传文档：加载 → 分段 → 向量化 → 存入 Chroma"""
    loader = _get_text_loader(file_path)
    docs = loader.load()

    # 给每个文档片段打上 doc_id 标记
    for doc in docs:
        doc.metadata["doc_id"] = doc_id
        doc.metadata["source"] = file_path

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
    )
    chunks = splitter.split_documents(docs)

    _vectorstore.add_documents(chunks)
    return len(chunks)


def retrieve(query: str, top_k: int = 5) -> list:
    """检索：输入问题 → 返回最相关的文档片段"""
    results = _vectorstore.similarity_search(query, k=top_k)
    return [
        {"content": doc.page_content, "metadata": doc.metadata}
        for doc in results
    ]


def delete_document(doc_id: str):
    """删除指定 doc_id 的所有向量"""
    # Chroma 按 metadata 过滤删除
    collection = _vectorstore._collection
    collection.delete(where={"doc_id": doc_id})


def list_documents() -> list:
    """列出已存储的文档（按 doc_id 去重）"""
    collection = _vectorstore._collection
    result = collection.get(include=["metadatas"])
    seen = set()
    docs = []
    if result["metadatas"]:
        for meta in result["metadatas"]:
            doc_id = meta.get("doc_id", "")
            if doc_id and doc_id not in seen:
                seen.add(doc_id)
                docs.append({"doc_id": doc_id, "source": meta.get("source", "")})
    return docs
