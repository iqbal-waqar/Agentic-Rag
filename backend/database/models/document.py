from sqlalchemy.orm import Session
from ..migrations.document import DocumentTable
import uuid
from typing import Optional
from datetime import datetime

class DocumentModel:
    def create(db: Session, filename: str, content: str, vector_id: str):
        doc = DocumentTable(
            id=uuid.uuid4(),
            filename=filename,
            content=content,
            vector_id=vector_id,
            created_at=datetime.utcnow()
        )
        db.add(doc)
        db.commit()
        return doc

    def get_by_id(db: Session, doc_id: uuid.UUID) -> Optional[DocumentTable]:
        return db.query(DocumentTable).filter(DocumentTable.id == doc_id).first()

    def get_all(db: Session):
        return db.query(DocumentTable).all()

    def delete(db: Session, doc_id: uuid.UUID):
        db.query(DocumentTable).filter(DocumentTable.id == doc_id).delete()
        db.commit()