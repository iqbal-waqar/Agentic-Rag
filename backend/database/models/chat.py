from sqlalchemy.orm import Session
from ..migrations.chat import ChatHistoryTable
import uuid
from typing import Optional, List
from datetime import datetime

class ChatModel:
    def create(db: Session, session_id: uuid.UUID, message: str, response: str, 
               is_user: bool, document_id: Optional[uuid.UUID] = None):
        chat = ChatHistoryTable(
            id=uuid.uuid4(),
            session_id=session_id,
            document_id=document_id,
            message=message,
            response=response,
            is_user=is_user,
            created_at=datetime.utcnow()
        )
        db.add(chat)
        db.commit()
        return chat

    def get_by_session(db: Session, session_id: uuid.UUID) -> List[ChatHistoryTable]:
        return db.query(ChatHistoryTable).filter(
            ChatHistoryTable.session_id == session_id
        ).order_by(ChatHistoryTable.created_at).all()

    def delete_session(db: Session, session_id: uuid.UUID):
        db.query(ChatHistoryTable).filter(
            ChatHistoryTable.session_id == session_id
        ).delete()
        db.commit()