from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid

class DocumentUpload(BaseModel):
    filename: str

class DocumentResponse(BaseModel):
    id: uuid.UUID
    filename: str
    vector_id: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class DocumentList(BaseModel):
    documents: list[DocumentResponse]

class DocumentDelete(BaseModel):
    message: str