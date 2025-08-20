from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid

class ChatMessage(BaseModel):
    message: str
    session_id: Optional[uuid.UUID] = None
    document_ids: Optional[list[str]] = None

class ChatResponse(BaseModel):
    response: str
    session_id: uuid.UUID
    message_type: str  

class ChatHistory(BaseModel):
    id: uuid.UUID
    session_id: uuid.UUID
    message: str
    response: str
    is_user: bool
    created_at: datetime
    document_id: Optional[uuid.UUID] = None

    class Config:
        from_attributes = True

class ChatHistoryList(BaseModel):
    history: list[ChatHistory]