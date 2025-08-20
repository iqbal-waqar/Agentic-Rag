import streamlit as st
import requests
import json
import uuid
from datetime import datetime
from typing import Dict, Any
import time


st.set_page_config(
    page_title="🤖 Agentic RAG Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_BASE_URL = "http://localhost:8000/api"
class AgenticChatbot:
    def delete_document(self, document_id):
        try:
            response = requests.delete(f"{self.api_base_url}/documents/{document_id}", timeout=10)
            if response.status_code == 200:
                result = response.json()
                return {"success": True, "message": result.get("message", "Document deleted successfully")}
            else:
                return {"error": f"Failed to delete document. Status: {response.status_code}"}
        except Exception as e:
            return {"error": f"Error deleting document: {str(e)}"}

    def delete_chat_history(self, session_id):
        try:
            response = requests.delete(f"{self.api_base_url}/chat/history/{session_id}", timeout=10)
            return response.status_code == 204
        except Exception:
            return False
    def __init__(self):
        self.api_base_url = API_BASE_URL
        self.session_id = self._get_or_create_session_id()
        
    def _get_or_create_session_id(self) -> str:
        if 'session_id' not in st.session_state:
            st.session_state.session_id = str(uuid.uuid4())
        return st.session_state.session_id
    
    def send_message(self, message: str) -> Dict[str, Any]:
        try:
            health_response = requests.get(f"{self.api_base_url.replace('/api', '')}/", timeout=5)
            if health_response.status_code != 200:
                return {"error": "Backend not accessible"}
            
            response = requests.post(
                f"{self.api_base_url}/chat/",
                json={
                    "message": message,
                    "session_id": self.session_id
                },
                timeout=60
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            return {"error": "Cannot connect to backend. Please make sure the backend server is running."}
        except requests.exceptions.Timeout:
            return {"error": "Request timed out. Please try again."}
        except requests.exceptions.RequestException as e:
            return {"error": f"Request failed: {str(e)}"}
        except Exception as e:
            return {"error": f"Unexpected error: {str(e)}"}
    
    def upload_document(self, file):
        try:
            files = {"file": (file.name, file.getvalue(), file.type)}
            response = requests.post(
                f"{self.api_base_url}/documents/upload",
                files=files,
                timeout=120
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            return {"error": "Cannot connect to backend for upload"}
        except requests.exceptions.Timeout:
            return {"error": "Upload timed out. File might be too large."}
        except requests.exceptions.RequestException as e:
            return {"error": f"Upload failed: {str(e)}"}
        except Exception as e:
            return {"error": f"Unexpected upload error: {str(e)}"}
    
    def get_documents(self):
        try:
            response = requests.get(f"{self.api_base_url}/documents/", timeout=10)
            response.raise_for_status()
            return response.json()
        except:
            return {"documents": []}

def get_message_type_label(message_type):
    """Get beautiful label styling for message type"""
    labels = {
        "rag": {
            "text": "📚 RAG",
            "color": "#667eea",
            "bg": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
        },
        "web_search": {
            "text": "🌐 Web Search", 
            "color": "#48bb78",
            "bg": "linear-gradient(135deg, #48bb78 0%, #38a169 100%)"
        },
        "greeting": {
            "text": "👋 Greeting",
            "color": "#ed8936", 
            "bg": "linear-gradient(135deg, #ed8936 0%, #dd6b20 100%)"
        },
        "general": {
            "text": "🤖 General",
            "color": "#9ca3af",
            "bg": "linear-gradient(135deg, #9ca3af 0%, #6b7280 100%)"
        }
    }
    
    return labels.get(message_type, labels["general"])

def initialize_session_state():
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'chatbot' not in st.session_state:
        st.session_state.chatbot = AgenticChatbot()
    if 'chat_sessions' not in st.session_state:
        st.session_state.chat_sessions = [{"id": "current", "title": "New Chat", "messages": []}]
    if 'current_session' not in st.session_state:
        st.session_state.current_session = "current"

def create_new_chat():
    session_id = str(uuid.uuid4())
    st.session_state.chat_sessions.append({
        "id": session_id, 
        "title": "New Chat", 
        "messages": []
    })
    st.session_state.current_session = session_id
    st.session_state.messages = []
    st.session_state.chatbot = AgenticChatbot()
    st.rerun()

def switch_chat(session_id):
    st.session_state.current_session = session_id
    for session in st.session_state.chat_sessions:
        if session["id"] == session_id:
            st.session_state.messages = session["messages"]
            break
    st.rerun()

def save_current_session():
    for session in st.session_state.chat_sessions:
        if session["id"] == st.session_state.current_session:
            session["messages"] = st.session_state.messages
            if st.session_state.messages and session["title"] == "New Chat":
                first_msg = st.session_state.messages[0]["content"][:30] + "..."
                session["title"] = first_msg
            break

def main():
    initialize_session_state()
    
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global Styling */
    .main {
        padding-top: 1rem;
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        font-family: 'Inter', sans-serif;
    }
    
    /* Sidebar Styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #ffffff 0%, #f9fafb 100%);
        border-right: 2px solid #e5e7eb;
        box-shadow: 2px 0 10px rgba(0,0,0,0.03);
    }
    
    /* Main content area */
    .block-container {
        padding-top: 2rem;
        background: rgba(255, 255, 255, 0.9);
        border-radius: 20px;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        backdrop-filter: blur(10px);
        margin: 1rem;
    }
    
    /* Chat Messages */
    .stChatMessage {
        padding: 1.5rem;
        border-radius: 20px;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        border: 1px solid rgba(255,255,255,0.2);
        backdrop-filter: blur(10px);
    }
    
    /* User messages */
    .stChatMessage[data-testid="user-message"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        margin-left: 2rem;
    }
    
    /* Assistant messages */
    .stChatMessage[data-testid="assistant-message"] {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9ff 100%);
        border: 2px solid #e8ecf7;
        margin-right: 2rem;
    }
    
    /* Input Styling */
    .stTextInput > div > div > input {
        border-radius: 25px;
        border: 2px solid #e8ecf7;
        padding: 1rem 1.5rem;
        background: rgba(255, 255, 255, 0.9);
        font-size: 16px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        outline: none;
    }
    
    /* Chat Input */
    .stChatInput > div > div > input {
        border-radius: 25px;
        border: 2px solid #e8ecf7;
        padding: 1rem 1.5rem;
        background: rgba(255, 255, 255, 0.95);
        font-size: 16px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    }
    
    .stChatInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* Button Styling */
    .stButton > button {
        border-radius: 25px;
        border: none;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 0.75rem 2rem;
        font-weight: 600;
        font-size: 14px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
    }
    
    /* File Uploader */
    .stFileUploader {
        background: linear-gradient(135deg, #f9fafb 0%, #ffffff 100%);
        border: 2px dashed #d1d5db;
        border-radius: 20px;
        padding: 2rem;
        text-align: center;
        transition: all 0.3s ease;
    }
    
    .stFileUploader:hover {
        border-color: #9ca3af;
        background: linear-gradient(135deg, #ffffff 0%, #f3f4f6 100%);
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
    }
    
    /* Titles and Headers */
    h1, h2, h3 {
        color: #2d3748;
        font-weight: 700;
        margin-bottom: 1rem;
        text-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    h1 {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 2.5rem;
    }
    
    /* Markdown Styling */
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: #1a202c;
        margin-top: 1.5rem;
        margin-bottom: 0.8rem;
        font-weight: 700;
    }
    
    /* Bold text in headings should also be black */
    .stMarkdown h1 strong, .stMarkdown h2 strong, .stMarkdown h3 strong {
        color: #1a202c !important;
        background: none !important;
        -webkit-background-clip: unset !important;
        -webkit-text-fill-color: #1a202c !important;
        font-weight: 700;
    }
    
    .stMarkdown strong {
        color: #5a67d8;
        font-weight: 600;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .stMarkdown ul {
        margin-left: 1.5rem;
        margin-bottom: 1rem;
    }
    
    .stMarkdown li {
        margin-bottom: 0.5rem;
        line-height: 1.6;
        color: #4a5568;
    }
    
    .stMarkdown p {
        line-height: 1.8;
        margin-bottom: 1rem;
        color: #4a5568;
    }
    
    /* Code blocks */
    .stMarkdown code {
        background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
        padding: 0.3rem 0.6rem;
        border-radius: 8px;
        font-family: 'Fira Code', monospace;
        border: 1px solid #e2e8f0;
        color: #5a67d8;
        font-weight: 500;
    }
    
    /* Horizontal rules */
    .stMarkdown hr {
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent, #c8d4f0, transparent);
        margin: 2rem 0;
    }
    
    /* Delete Buttons */
    .stButton > button[title="Delete document"] {
        background: linear-gradient(135deg, #fc8181 0%, #f56565 100%);
        color: white;
        border: none;
        border-radius: 50%;
        width: 40px;
        height: 40px;
        padding: 0;
        font-size: 16px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(245, 101, 101, 0.3);
    }
    
    .stButton > button[title="Delete document"]:hover {
        transform: scale(1.1) rotate(5deg);
        box-shadow: 0 6px 20px rgba(245, 101, 101, 0.4);
    }
    
    .stButton > button[title="Confirm delete"] {
        background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
        color: white;
        border: none;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
        padding: 0.5rem 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(72, 187, 120, 0.3);
    }
    
    .stButton > button[title="Cancel delete"] {
        background: linear-gradient(135deg, #a0aec0 0%, #718096 100%);
        color: white;
        border: none;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
        padding: 0.5rem 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(160, 174, 192, 0.3);
    }
    
    /* Document List */
    .stWrite p {
        margin-bottom: 0.8rem;
        color: #4a5568;
        font-weight: 500;
    }
    
    /* Success/Error Messages */
    .stSuccess {
        background: linear-gradient(135deg, #c6f6d5 0%, #9ae6b4 100%);
        border: 2px solid #68d391;
        border-radius: 15px;
        padding: 1rem;
        color: #22543d;
        font-weight: 600;
    }
    
    .stError {
        background: linear-gradient(135deg, #fed7d7 0%, #feb2b2 100%);
        border: 2px solid #fc8181;
        border-radius: 15px;
        padding: 1rem;
        color: #742a2a;
        font-weight: 600;
    }
    
    .stWarning {
        background: linear-gradient(135deg, #fefcbf 0%, #faf089 100%);
        border: 2px solid #f6e05e;
        border-radius: 15px;
        padding: 1rem;
        color: #744210;
        font-weight: 600;
    }
    
    .stInfo {
        background: linear-gradient(135deg, #bee3f8 0%, #90cdf4 100%);
        border: 2px solid #63b3ed;
        border-radius: 15px;
        padding: 1rem;
        color: #2a4365;
        font-weight: 600;
    }
    
    /* Sidebar Elements */
    .css-1d391kg .stButton > button {
        background: linear-gradient(135deg, #f3f4f6 0%, #e5e7eb 100%);
        color: #374151;
        border: 2px solid #d1d5db;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .css-1d391kg .stButton > button:hover {
        background: linear-gradient(135deg, #e5e7eb 0%, #d1d5db 100%);
        color: #1f2937;
        border-color: #9ca3af;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    
    /* Spinner */
    .stSpinner {
        color: #667eea !important;
    }
    
    /* Selectbox */
    .stSelectbox > div > div {
        background: rgba(255, 255, 255, 0.9);
        border: 2px solid #e8ecf7;
        border-radius: 15px;
        transition: all 0.3s ease;
    }
    
    .stSelectbox > div > div:focus-within {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }
    
    /* Animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .stChatMessage {
        animation: fadeIn 0.5s ease-out;
    }
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #5a67d8 0%, #6b46c1 100%);
    }
    </style>
    """, unsafe_allow_html=True)
    
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem 0; margin-bottom: 1rem; background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%); border-radius: 15px; border: 2px solid #e5e7eb; box-shadow: 0 4px 15px rgba(0,0,0,0.05);">
            <h1 style="margin: 0; font-size: 1.5rem; font-weight: 700; color: #374151;">🤖 Agentic RAG</h1>
            <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem; color: #6b7280;">AI Assistant</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("➕ New Chat", use_container_width=True):
            create_new_chat()
        
        st.markdown("---")
        
        st.markdown("""
        <div style="text-align: center; margin: 1rem 0;">
            <h3 style="color: #374151; font-weight: 600; margin-bottom: 0.5rem;">💬 Chat History</h3>
            <div style="width: 40px; height: 2px; background: linear-gradient(135deg, #9ca3af 0%, #6b7280 100%); margin: 0 auto; border-radius: 1px;"></div>
        </div>
        """, unsafe_allow_html=True)
        for session in st.session_state.chat_sessions:
            is_current = session["id"] == st.session_state.current_session
            if st.button(
                f"{'🟢 ' if is_current else '⚪ '}{session['title']}", 
                key=f"chat_{session['id']}",
                use_container_width=True
            ):
                if not is_current:
                    save_current_session()
                    switch_chat(session["id"])
        
        st.markdown("---")
        
        st.markdown("""
        <div style="text-align: center; margin: 1rem 0;">
            <h3 style="color: #374151; font-weight: 600; margin-bottom: 0.5rem;">📄 Documents</h3>
            <div style="width: 40px; height: 2px; background: linear-gradient(135deg, #9ca3af 0%, #6b7280 100%); margin: 0 auto; border-radius: 1px;"></div>
        </div>
        """, unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Upload Document", 
            type=['pdf', 'docx', 'txt'],
            help="Upload PDF, DOCX, or TXT files"
        )
        
        if uploaded_file and st.button("Upload", use_container_width=True):
            with st.spinner("Uploading..."):
                result = st.session_state.chatbot.upload_document(uploaded_file)
                if result and isinstance(result, dict) and "error" not in result:
                    st.success("✅ Uploaded successfully!")
                    time.sleep(1)
                    st.rerun()
                elif result and isinstance(result, dict) and "error" in result:
                    st.error(f"❌ {result['error']}")
                else:
                    st.error("❌ Upload failed. Please try again.")
        
        docs_data = st.session_state.chatbot.get_documents()
        if docs_data and docs_data.get('documents'):
            col1, col2 = st.columns([2, 1])
            with col1:
                st.write("**Uploaded Files:**")
            with col2:
                if len(docs_data['documents']) > 1:
                    if st.button("🗑️ All", help="Delete all documents", use_container_width=True, key="delete_all"):
                        if st.session_state.get('confirm_delete_all', False):
                            with st.spinner("Deleting all documents..."):
                                success_count = 0
                                for doc in docs_data['documents']:
                                    result = st.session_state.chatbot.delete_document(doc['id'])
                                    if result and isinstance(result, dict) and "error" not in result:
                                        success_count += 1
                                if success_count > 0:
                                    st.success(f"✅ Deleted {success_count} documents!")
                                    st.session_state.confirm_delete_all = False
                                    time.sleep(1)
                                    st.rerun()
                        else:
                            st.session_state.confirm_delete_all = True
                            st.warning("Click again to confirm deleting ALL documents")
                            st.rerun()
            
            if 'delete_confirm' not in st.session_state:
                st.session_state.delete_confirm = {}
            
            for doc in docs_data['documents'][:5]: 
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"📄 {doc['filename']}")
                with col2:
                    doc_id = str(doc['id'])
                    
                    if st.session_state.delete_confirm.get(doc_id, False):
                        subcol1, subcol2 = st.columns(2)
                        with subcol1:
                            if st.button("✅", key=f"confirm_{doc_id}", help="Confirm delete", use_container_width=True):
                                with st.spinner("Deleting..."):
                                    result = st.session_state.chatbot.delete_document(doc['id'])
                                    if result and isinstance(result, dict) and "error" not in result:
                                        st.success("✅ Document deleted!")
                                        st.session_state.delete_confirm[doc_id] = False
                                        time.sleep(1)
                                        st.rerun()
                                    elif result and isinstance(result, dict) and "error" in result:
                                        st.error(f"❌ {result['error']}")
                                        st.session_state.delete_confirm[doc_id] = False
                                    else:
                                        st.error("❌ Delete failed. Please try again.")
                                        st.session_state.delete_confirm[doc_id] = False
                        with subcol2:
                            if st.button("❌", key=f"cancel_{doc_id}", help="Cancel delete", use_container_width=True):
                                st.session_state.delete_confirm[doc_id] = False
                                st.rerun()
                    else:
                        if st.button("🗑️", key=f"delete_{doc_id}", help="Delete document", use_container_width=True):
                            st.session_state.delete_confirm[doc_id] = True
                            st.rerun()
    
    st.markdown("""
    <div style="text-align: center; padding: 2rem 0; margin-bottom: 2rem;">
        <h1 style="font-size: 3rem; margin-bottom: 0.5rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">
            🤖 Agentic RAG Assistant
        </h1>
        <p style="font-size: 1.2rem; color: #6b7280; margin-bottom: 0; font-weight: 400;">
            Intelligent conversations powered by RAG, Web Search & Smart Routing
        </p>
        <div style="width: 100px; height: 4px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); margin: 1rem auto; border-radius: 2px;"></div>
    </div>
    """, unsafe_allow_html=True)
    
    chat_container = st.container()
    
    with chat_container:
        if st.session_state.messages:
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    if message["role"] == "assistant":
                        message_type = message.get("message_type", "general")
                        label_info = get_message_type_label(message_type)
                        
                        st.markdown(f"""
                        <div style="margin-bottom: 1rem;">
                            <span style="
                                display: inline-block;
                                background: {label_info['bg']};
                                color: white;
                                padding: 0.3rem 0.8rem;
                                border-radius: 15px;
                                font-size: 0.75rem;
                                font-weight: 600;
                                text-transform: uppercase;
                                letter-spacing: 0.5px;
                                box-shadow: 0 2px 8px rgba(0,0,0,0.15);
                                margin-bottom: 0.5rem;
                            ">
                                {label_info['text']}
                            </span>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        st.markdown(message["content"])
                    else:
                        st.write(message["content"])
        else:
            st.markdown("""
            <div style="text-align: center; padding: 3rem 2rem; background: linear-gradient(135deg, #f8f9ff 0%, #ffffff 100%); border-radius: 20px; border: 2px solid #e8ecf7; margin: 2rem 0;">
                <div style="font-size: 4rem; margin-bottom: 1rem;">👋</div>
                <h2 style="color: #667eea; margin-bottom: 1rem; font-weight: 600;">Welcome to Your AI Assistant!</h2>
                <p style="color: #6b7280; font-size: 1.1rem; line-height: 1.6; margin-bottom: 1.5rem;">
                    I'm here to help you with questions, document analysis, and web searches. 
                    <br>Start a conversation by typing a message below!
                </p>
                <div style="display: flex; justify-content: center; gap: 2rem; flex-wrap: wrap; margin-top: 2rem;">
                    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 1rem 1.5rem; border-radius: 15px; font-weight: 600; box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);">
                        📚 Document Analysis
                    </div>
                    <div style="background: linear-gradient(135deg, #48bb78 0%, #38a169 100%); color: white; padding: 1rem 1.5rem; border-radius: 15px; font-weight: 600; box-shadow: 0 4px 15px rgba(72, 187, 120, 0.3);">
                        🌐 Web Search
                    </div>
                    <div style="background: linear-gradient(135deg, #ed8936 0%, #dd6b20 100%); color: white; padding: 1rem 1.5rem; border-radius: 15px; font-weight: 600; box-shadow: 0 4px 15px rgba(237, 137, 54, 0.3);">
                        🧠 Smart Routing
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    user_input = st.chat_input("✨ Ask me anything... I can help with documents, web searches, and more!")
    
    if user_input:
        user_message = {
            "role": "user",
            "content": user_input,
            "timestamp": datetime.now()
        }
        st.session_state.messages.append(user_message)
        
        with st.chat_message("user"):
            st.write(user_input)
        
        with st.chat_message("assistant"):
            thinking_placeholder = st.empty()
            thinking_placeholder.write("🤔 Thinking...")
            
            response_data = st.session_state.chatbot.send_message(user_input)
            thinking_placeholder.empty()
            
            if response_data and "error" not in response_data:
                response_text = response_data.get('response', 'Sorry, I could not process your request.')
                message_type = response_data.get('message_type', 'general')
                
                label_info = get_message_type_label(message_type)
                st.markdown(f"""
                <div style="margin-bottom: 1rem;">
                    <span style="
                        display: inline-block;
                        background: {label_info['bg']};
                        color: white;
                        padding: 0.3rem 0.8rem;
                        border-radius: 15px;
                        font-size: 0.75rem;
                        font-weight: 600;
                        text-transform: uppercase;
                        letter-spacing: 0.5px;
                        box-shadow: 0 2px 8px rgba(0,0,0,0.15);
                        margin-bottom: 0.5rem;
                    ">
                        {label_info['text']}
                    </span>
                </div>
                """, unsafe_allow_html=True)
                
                response_placeholder = st.empty()
                
                import re
                
                chunks = []
                
                sections = response_text.split('\n\n')
                
                for section in sections:
                    if section.strip():
                        if section.strip().startswith('**') and section.strip().endswith('**'):
                            chunks.append(section.strip() + '\n\n')
                        elif '•' in section or section.strip().startswith('•'):
                            bullet_lines = section.split('\n')
                            current_chunk = ""
                            for line in bullet_lines:
                                if line.strip().startswith('•') and current_chunk:
                                    chunks.append(current_chunk.strip() + '\n\n')
                                    current_chunk = line.strip() + '\n'
                                else:
                                    current_chunk += line + '\n'
                            if current_chunk.strip():
                                chunks.append(current_chunk.strip() + '\n\n')
                        else:
                            sentences = re.split(r'(?<=[.!?])\s+', section)
                            for sentence in sentences:
                                if sentence.strip():
                                    chunks.append(sentence.strip() + ' ')
                            chunks.append('\n\n')
                
                streamed_content = ""
                for i, chunk in enumerate(chunks):
                    streamed_content += chunk
                    response_placeholder.markdown(streamed_content)
                    
                    if chunk.strip().startswith('**'): 
                        time.sleep(0.3)
                    elif chunk.strip().startswith('•'):  
                        time.sleep(0.15)
                    elif chunk.strip() == '': 
                        time.sleep(0.05)
                    else:  
                        time.sleep(0.08)
                
                
                response_placeholder.markdown(response_text)
                assistant_message = {
                    "role": "assistant",
                    "content": response_text,
                    "message_type": message_type,
                    "timestamp": datetime.now()
                }
                st.session_state.messages.append(assistant_message)
                
            elif response_data and "error" in response_data:
                error_msg = response_data["error"]
                st.error(f"❌ {error_msg}")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"Error: {error_msg}",
                    "timestamp": datetime.now()
                })
            else:
                error_msg = "Sorry, I'm having trouble connecting. Please try again."
                st.error(error_msg)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_msg,
                    "timestamp": datetime.now()
                })
        
        save_current_session()
        st.rerun()

if __name__ == "__main__":
    main()