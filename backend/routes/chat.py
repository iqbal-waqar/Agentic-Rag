from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import Optional
import uuid
from ..database.db import get_db
from ..database.models.chat import ChatModel
from ..schemas.chat import ChatMessage, ChatResponse
from ..interactors.chat import ChatInteractor

router = APIRouter()
chat_interactor = ChatInteractor()

@router.post("/", response_model=ChatResponse)
async def chat(
    chat_message: ChatMessage,
    db: Session = Depends(get_db)
):
    return await chat_interactor.process_message(
        db=db,
        message=chat_message.message,
        session_id=chat_message.session_id,
        document_ids=chat_message.document_ids
    )

# Delete all chat history for a session
@router.delete("/history/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat_history(session_id: uuid.UUID, db: Session = Depends(get_db)):
    ChatModel.delete_session(db, session_id)
    return