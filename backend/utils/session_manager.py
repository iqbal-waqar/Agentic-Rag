import uuid
from typing import Dict, Optional
from datetime import datetime, timedelta

class SessionManager:
    def __init__(self):
        self.sessions: Dict[uuid.UUID, dict] = {}
        self.session_timeout = timedelta(hours=24)  # 24 hour timeout
    
    def create_session(self) -> uuid.UUID:
        session_id = uuid.uuid4()
        self.sessions[session_id] = {
            'created_at': datetime.utcnow(),
            'last_activity': datetime.utcnow(),
            'message_count': 0
        }
        return session_id
    
    def get_session(self, session_id: uuid.UUID) -> Optional[dict]:
        if session_id not in self.sessions:
            return None
        
        session = self.sessions[session_id]
        if self._is_session_expired(session):
            self.delete_session(session_id)
            return None
        
        return session
    
    def update_session_activity(self, session_id: uuid.UUID):
        if session_id in self.sessions:
            self.sessions[session_id]['last_activity'] = datetime.utcnow()
            self.sessions[session_id]['message_count'] += 1
    
    def delete_session(self, session_id: uuid.UUID):
        if session_id in self.sessions:
            del self.sessions[session_id]
    
    def cleanup_expired_sessions(self):
        expired_sessions = []
        for session_id, session in self.sessions.items():
            if self._is_session_expired(session):
                expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            self.delete_session(session_id)
    
    def _is_session_expired(self, session: dict) -> bool:
        return datetime.utcnow() - session['last_activity'] > self.session_timeout

session_manager = SessionManager()