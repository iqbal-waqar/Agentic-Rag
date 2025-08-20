from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
import uuid
from ..database.db import get_db
from ..schemas.document import DocumentResponse, DocumentList, DocumentDelete
from ..interactors.document import DocumentInteractor

router = APIRouter()
document_interactor = DocumentInteractor()

@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    return await document_interactor.upload_document(db, file)

@router.get("/", response_model=DocumentList)
async def list_documents(db: Session = Depends(get_db)):
    return document_interactor.list_documents(db)

@router.delete("/{document_id}", response_model=DocumentDelete)
async def delete_document(document_id: uuid.UUID, db: Session = Depends(get_db)):
    return document_interactor.delete_document(db, document_id)