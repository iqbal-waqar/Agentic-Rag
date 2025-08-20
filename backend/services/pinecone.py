import os
from typing import List
from pinecone import Pinecone, ServerlessSpec
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_pinecone import PineconeVectorStore
from dotenv import load_dotenv

load_dotenv()

class PineconeService:
    def __init__(self):
        self.api_key = os.getenv("PINECONE_API_KEY")
        self.region = os.getenv("PINECONE_REGION", "us-east-1")
        self.index_name = os.getenv("PINECONE_INDEX", "rag-index")
        
        if not self.api_key:
            raise ValueError("PINECONE_API_KEY not found in environment variables")
        
        self.pc = Pinecone(api_key=self.api_key)
        
        embedding_model = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
        self.embeddings = HuggingFaceEmbeddings(model_name=embedding_model)
        
        chunk_size = int(os.getenv("CHUNK_SIZE", "800"))
        chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "150"))
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        
        self._ensure_index_exists()
        
        self.vector_store = PineconeVectorStore(
            index_name=self.index_name,
            embedding=self.embeddings,
            pinecone_api_key=self.api_key
        )
    
    def _ensure_index_exists(self) -> None:
        existing_indexes = [index.name for index in self.pc.list_indexes()]
        
        if self.index_name not in existing_indexes:
            self.pc.create_index(
                name=self.index_name,
                dimension=384,
                metric="cosine",
                spec=ServerlessSpec(
                    cloud="aws",
                    region=self.region
                )
            )
    
    def add_document(self, document_id: str, filename: str, content: str) -> str:
        try:
            document = Document(
                page_content=content, 
                metadata={
                    "document_id": document_id,
                    "filename": filename
                }
            )
            
            chunks = self.text_splitter.split_documents([document])
            
            for i, chunk in enumerate(chunks):
                chunk.metadata["chunk_index"] = i
            
            self.vector_store.add_documents(chunks)
            
            return document_id
            
        except Exception as e:
            raise Exception(f"Error adding document to Pinecone: {str(e)}")
    
    def search_similar(self, query: str, top_k: int = 5, document_ids: list = None) -> List[dict]:
        try:
            search_k = top_k * 2 if document_ids else top_k
            results = self.vector_store.similarity_search_with_score(query, k=search_k)
            
            formatted_results = []
            for document, score in results:
                doc_id = document.metadata.get("document_id", "")
                
                if document_ids and doc_id not in document_ids:
                    continue
                    
                formatted_results.append({
                    "content": document.page_content,
                    "filename": document.metadata.get("filename", ""),
                    "document_id": doc_id,
                    "score": score
                })
                
                if len(formatted_results) >= top_k:
                    break
            
            return formatted_results[:top_k]
        except Exception as e:
            raise Exception(f"Error searching in Pinecone: {str(e)}")
    

    def delete_document(self, document_id: str) -> None:
        try:
            index = self.pc.Index(self.index_name)
            index.delete(filter={"document_id": document_id})
        except Exception as e:
            raise Exception(f"Error deleting document from Pinecone: {str(e)}")
    
