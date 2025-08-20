import uuid
from sqlalchemy.orm import Session
from fastapi import HTTPException, UploadFile

from ..database.models.document import DocumentModel
from ..services.pinecone import PineconeService
from ..utils.file_handler import FileHandler
from ..schemas.document import DocumentResponse, DocumentList, DocumentDelete

class DocumentInteractor:
    def __init__(self):
        self.pinecone_service = PineconeService()
        self.file_handler = FileHandler()
    
    async def upload_document(self, db: Session, file: UploadFile) -> DocumentResponse:
        try:
            original_filename, file_path = await self.file_handler.save_file(file)
            
            content = self.file_handler.extract_text(file_path)
            
            if not content.strip():
                self.file_handler.delete_file(file_path)
                raise HTTPException(status_code=400, detail="No text content found in file")
            
            document_id = str(uuid.uuid4())
            
            vector_id = self.pinecone_service.add_document(document_id, original_filename, content)
            
            document = DocumentModel.create(
                db=db,
                filename=original_filename,
                content=content,
                vector_id=vector_id
            )
            
            self.file_handler.delete_file(file_path)
            
            return DocumentResponse.model_validate(document)
            
        except HTTPException:
            raise
        except Exception as e:
            if 'file_path' in locals():
                self.file_handler.delete_file(file_path)
            raise HTTPException(status_code=500, detail=f"Error uploading document: {str(e)}")
    
    def list_documents(self, db: Session) -> DocumentList:
        documents = DocumentModel.get_all(db)
        return DocumentList(documents=[DocumentResponse.model_validate(doc) for doc in documents])
    
    def delete_document(self, db: Session, document_id: uuid.UUID) -> DocumentDelete:
        try:
            document = DocumentModel.get_by_id(db, document_id)
            if not document:
                raise HTTPException(status_code=404, detail="Document not found")
            
            if document.vector_id:
                self.pinecone_service.delete_document(str(document.id))
            
            DocumentModel.delete(db, document_id)
            
            return DocumentDelete(message="Document deleted successfully")
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")