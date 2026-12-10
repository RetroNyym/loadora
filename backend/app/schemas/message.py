from pydantic import AliasPath, BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime

class MessageCreate(BaseModel):
    receiver_id: int = Field(gt=0)
    load_id: Optional[int] = Field(default=None, gt=0)
    content: str = Field(max_length=4000)

    @field_validator("content")
    @classmethod
    def strip_content(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Mesaj boş olamaz")
        return value

class MessageResponse(BaseModel):
    id: int
    sender_id: int
    receiver_id: int
    sender_username: str = Field(validation_alias=AliasPath('sender', 'username'))
    receiver_username: str = Field(validation_alias=AliasPath('receiver', 'username'))
    load_id: Optional[int] = None
    content: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True
