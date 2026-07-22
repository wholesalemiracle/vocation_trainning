# routers/business_class.py - 商务数据 CRUD 接口（SQLAlchemy 版）
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional

from backend.database import get_db
from backend.models import BusinessData as BusinessDataModel, User
from schemas import (
    BusinessDataCreate,
    BusinessDataUpdate,
    BusinessDataResponse,
    BusinessDataListResponse,
)
from routers.auth import get_current_user

router = APIRouter(
    prefix="/business",
    tags=["business"],
)


def _serialize(item: BusinessDataModel) -> dict:
    return {
        "id": item.id,
        "title": item.title,
        "content": item.content,
        "amount": item.amount,
        "status": item.status,
        "owner_id": item.owner_id,
        "created_at": item.created_at,
        "updated_at": item.updated_at,
        "owner": None,
    }


@router.get("/", response_model=BusinessDataListResponse)
def get_business_list(
    status: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(BusinessDataModel)

    if status:
        query = query.filter(BusinessDataModel.status == status)

    if search:
        kw = f"%{search}%"
        query = query.filter(
            (BusinessDataModel.title.ilike(kw))
            | (BusinessDataModel.content.ilike(kw))
        )

    items = query.all()
    return {
        "total": len(items),
        "items": [_serialize(it) for it in items],
    }


@router.get("/{item_id}", response_model=BusinessDataResponse)
def get_business_detail(item_id: int, db: Session = Depends(get_db)):
    item = db.query(BusinessDataModel).filter(BusinessDataModel.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail=f"ID为{item_id}的商务数据不存在")
    return _serialize(item)


@router.post("/", response_model=BusinessDataResponse)
def create_business(
    item: BusinessDataCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    new_item = BusinessDataModel(
        title=item.title,
        content=item.content,
        amount=item.amount,
        status=item.status,
        owner_id=current_user.id,
    )
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return _serialize(new_item)


@router.put("/{item_id}", response_model=BusinessDataResponse)
def update_business(
    item_id: int,
    item: BusinessDataUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = db.query(BusinessDataModel).filter(BusinessDataModel.id == item_id).first()
    if not existing:
        raise HTTPException(status_code=404, detail="数据不存在")

    update_data = item.model_dump(exclude_unset=True)
    # owner_id 不允许通过接口修改，始终属于创建者
    update_data.pop("owner_id", None)
    for field, value in update_data.items():
        setattr(existing, field, value)

    db.commit()
    db.refresh(existing)
    return _serialize(existing)


@router.delete("/{item_id}")
def delete_business(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    item = db.query(BusinessDataModel).filter(BusinessDataModel.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="数据不存在")
    db.delete(item)
    db.commit()
    return {"message": f"商务数据 {item_id} 已删除"}
