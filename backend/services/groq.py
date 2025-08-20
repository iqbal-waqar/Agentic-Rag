import os
from langchain_groq import ChatGroq
from typing import List, Dict
from dotenv import load_dotenv
from .prompts import PromptService
from .formatter import ResponseFormatterService

load_dotenv()

class GroqService:
    def __init__(self):
        self.llm = ChatGroq(
            api_key=os.getenv("GROQ_API_KEY"),
            model_name=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            temperature=0.1
        )
        self.prompt_service = PromptService()
        self.formatter = ResponseFormatterService()
    
    def generate_greeting_response(self, query: str) -> str:
        prompt = self.prompt_service.get_greeting_response_prompt(query)
        response = self.llm.invoke(prompt)
        return response.content.strip()
    
    def generate_rag_response(self, query: str, documents: List[Dict]) -> str:
        doc_context = "\n\n".join([
            f"Document: {doc['filename']}\nContent: {doc['content']}"
            for doc in documents
        ])
        prompt = self.prompt_service.get_document_query_prompt(doc_context, query)
        response = self.llm.invoke(prompt)
        formatted = self.formatter.format_response(response.content)
        return formatted
    
    def generate_web_search_response(self, query: str, web_results: List[Dict]) -> str:
        web_context = "\n\n".join([
            f"Source: {result.get('title', 'Unknown')}\nContent: {result.get('content', '')}"
            for result in web_results
        ])
        prompt = self.prompt_service.get_search_synthesis_prompt(web_context, query)
        response = self.llm.invoke(prompt)
        formatted = self.formatter.format_response(response.content)
        return formatted


