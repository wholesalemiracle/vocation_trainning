# routers/knowledge.py - 知识库管理接口
import os
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.database import get_db
from backend.services.rag_service import ingest_document, retrieve, delete_document, list_documents
from routers.auth import get_current_user

router = APIRouter(prefix="/knowledge", tags=["知识库"])

UPLOAD_DIR = "./uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    _=Depends(get_current_user),
):
    """上传文档到知识库"""
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ("txt", "pdf", "docx", "md"):
        raise HTTPException(status_code=400, detail="仅支持 txt/pdf/docx/md 格式")

    doc_id = uuid.uuid4().hex[:12]
    file_path = os.path.join(UPLOAD_DIR, f"{doc_id}_{file.filename}")
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    try:
        chunk_count = ingest_document(file_path, doc_id)
        return {"doc_id": doc_id, "filename": file.filename, "chunks": chunk_count}
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"文档处理失败: {str(e)}")


@router.get("/list")
def list_knowledge(_=Depends(get_current_user)):
    """获取知识库文档列表"""
    return list_documents()


@router.delete("/{doc_id}")
def delete_knowledge(doc_id: str, _=Depends(get_current_user)):
    """删除文档"""
    delete_document(doc_id)
    # 清理上传的文件
    for f in os.listdir(UPLOAD_DIR):
        if f.startswith(doc_id):
            os.remove(os.path.join(UPLOAD_DIR, f))
    return {"message": "文档已删除"}


@router.post("/search")
def search_knowledge(req: SearchRequest, _=Depends(get_current_user)):
    """知识库检索测试"""
    results = retrieve(req.query, req.top_k)
    return {"query": req.query, "results": results}
