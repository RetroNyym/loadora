from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models import Message
from app.schemas.message import MessageCreate, MessageResponse
from app.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/api/messages", tags=["messages"])

@router.post("/", response_model=MessageResponse)
def send_message(
    message: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if message.receiver_id == current_user.id:
        raise HTTPException(status_code=400, detail="Kendinize mesaj gönderemezsiniz")

    new_message = Message(
        **message.model_dump(),
        sender_id=current_user.id
    )
    db.add(new_message)
    db.commit()
    db.refresh(new_message)
    return new_message

@router.get("/", response_model=list[MessageResponse])
def get_messages(
    with_user: Optional[int] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Message).filter(
        (Message.sender_id == current_user.id) | (Message.receiver_id == current_user.id)
    )

    if with_user:
        query = query.filter(
            (Message.sender_id == with_user) | (Message.receiver_id == with_user)
        )

    messages = query.order_by(Message.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return messages

@router.put("/{message_id}/read")
def mark_as_read(
    message_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    message = db.query(Message).filter(Message.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail="Mesaj bulunamadı")
    if message.receiver_id != current_user.id:
        raise HTTPException(status_code=403, detail="Bu mesajı okundu olarak işaretleyemezsiniz")

    message.is_read = True
    db.commit()
    return {"message": "Mesaj okundu olarak işaretlendi"}

@router.get("/unread/count")
def get_unread_count(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    count = db.query(Message).filter(
        Message.receiver_id == current_user.id,
        Message.is_read == False
    ).count()
    return {"unread_count": count}
