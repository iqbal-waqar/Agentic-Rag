import uuid
import traceback
from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException

from ..database.models.chat import ChatModel
from ..services.agents import AgentService
from ..utils.session_manager import session_manager
from ..schemas.chat import ChatResponse

class ChatInteractor:
    def __init__(self):
        self.agent_service = AgentService()
    
    async def process_message(self, db: Session, message: str, session_id: Optional[uuid.UUID] = None, document_ids: Optional[list[str]] = None) -> ChatResponse:
        try:
            if session_id is None:
                session_id = session_manager.create_session()
            else:
                session_info = session_manager.get_session(session_id)
                if session_info is None:
                    session_id = session_manager.create_session()
            session_manager.update_session_activity(session_id)
            chat_history_raw = ChatModel.get_by_session(db, session_id)
            formatted_history = [
                {
                    "message": chat.message,
                    "response": chat.response,
                    "is_user": chat.is_user
                }
                for chat in chat_history_raw
            ]
            agent_result = await self.agent_service.process_message(
                query=message,
                session_id=str(session_id),
                chat_history=formatted_history,
                document_ids=document_ids
            )
            response = agent_result["response"]
            message_type = agent_result["message_type"]
            ChatModel.create(
                db=db,
                session_id=session_id,
                message=message,
                response="", 
                is_user=True
            )
            
            ChatModel.create(
                db=db,
                session_id=session_id,
                message="",  
                response=response,
                is_user=False
            )
            
            return ChatResponse(
                response=response,
                session_id=session_id,
                message_type=message_type
            )
            
        except Exception as e:
            error_details = traceback.format_exc()
            print(f"Chat processing error: {error_details}")
            raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)} - {error_details[:200]}")
    
