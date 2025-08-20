from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from ..db import Base
import uuid

class ChatHistoryTable(Base):
    __tablename__ = "chat_history"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    document_id = Column(UUID(as_uuid=True), ForeignKey('documents.id'), nullable=True)
    message = Column(Text, nullable=True)
    response = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False)
    is_user = Column(Boolean, nullable=False)