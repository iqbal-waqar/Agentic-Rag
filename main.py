from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes.chat import router as chat_router
from backend.routes.document import router as document_router

app = FastAPI(
    title="Agentic RAG Chatbot",
    description="Simple RAG chatbot with document upload and intelligent routing",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router, prefix="/api/chat", tags=["chat"])
app.include_router(document_router, prefix="/api/documents", tags=["documents"])

@app.get("/")
def home():
    return {
        "message": "🤖 Agentic RAG Chatbot API",
        "version": "1.0.0",
    }
