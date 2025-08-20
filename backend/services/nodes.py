from langchain_core.messages import AIMessage
from .types import AgentState
from .pinecone import PineconeService
from .groq import GroqService
from .tavily import TavilyService
from .prompts import PromptService
from .query_analyzer import QueryAnalyzerService

class AgentNodes:
    def __init__(self):
        self.pinecone_service = PineconeService()
        self.groq_service = GroqService()
        self.tavily_service = TavilyService()
        self.prompt_service = PromptService()
        self.query_analyzer = QueryAnalyzerService()
    
    def classify_intent_node(self, state: AgentState) -> AgentState:
        query = state["query"]
        is_greeting = self.prompt_service.is_greeting_query(query)
        if is_greeting:
            state["intent"] = "greeting"
            return state

        web_keywords = [
            "latest", "current", "today", "recent", "news", "weather", "stock", "price", "score", "trending", "happening", "update", "live", "event", "breaking"
        ]
        query_lower = query.lower()
        if any(word in query_lower for word in web_keywords):
            state["intent"] = "web_search"
            return state

        if self.query_analyzer.is_code_request(query):
            state["intent"] = "web_search"
            return state

        try:
            document_ids = state.get("document_ids", None)
            quick_results = self.pinecone_service.search_similar(query, top_k=3, document_ids=document_ids)
            
            if quick_results:
                top_result = quick_results[0]
                similarity_score = top_result["score"]
                content_relevant = self.query_analyzer.check_content_relevance(query, top_result["content"])
                
                if similarity_score >= 0.25 and content_relevant:
                    state["intent"] = "rag"
                    state["rag_results"] = quick_results 
                    return state
            
        except Exception as e:
            pass
        
        prompt_text = self.prompt_service.get_router_prompt(query)
        response = self.groq_service.llm.invoke(prompt_text)
        intent = response.content.strip().lower()
        
        if intent not in ["rag", "web_search"]:
            intent = "web_search" 
        state["intent"] = intent
        return state
    
    def handle_greeting_node(self, state: AgentState) -> AgentState:
        query = state["query"]
        response = self.groq_service.generate_greeting_response(query)
        
        state["messages"] = [AIMessage(content=response)]
        return state
    
    def rag_search_node(self, state: AgentState) -> AgentState:
        if "rag_results" in state and state["rag_results"]:
            return state
            
        query = state["query"]
        document_ids = state.get("document_ids", None)
        try:
            results = self.pinecone_service.search_similar(query, top_k=5, document_ids=document_ids)
            state["rag_results"] = results
        except Exception:
            state["rag_results"] = []
        return state
    
    def grade_documents_node(self, state: AgentState) -> AgentState:
        rag_results = state["rag_results"]
        query = state["query"]
        
        if not rag_results:
            state["intent"] = "web_search"
            return state
        
        top_result = rag_results[0]
        similarity_score = top_result["score"]
        
        relevance_threshold = 0.3 
        
        if similarity_score < relevance_threshold:
            state["intent"] = "web_search"
            return state
        
        content_relevant = self.query_analyzer.check_content_relevance(query, top_result["content"])
        
        if not content_relevant:
            state["intent"] = "web_search"
        else:
            state["intent"] = "rag"
        
        return state
    
    def web_search_node(self, state: AgentState) -> AgentState:
        query = state["query"]
        
        try:
            results = self.tavily_service.search(query, max_results=5)
            state["web_results"] = results
        except Exception:
            state["web_results"] = []
        
        return state
    
    def generate_response_node(self, state: AgentState) -> AgentState:
        query = state["query"]
        intent = state["intent"]
        
        if intent == "rag" and state.get("rag_results"):
            response = self.groq_service.generate_rag_response(
                query, state["rag_results"]
            )
        elif state.get("web_results"):
            response = self.groq_service.generate_web_search_response(
                query, state["web_results"]
            )
        else:
            response = "I'm sorry, I couldn't find relevant information to answer your question. Could you please rephrase or ask something else?"
        
        state["messages"] = [AIMessage(content=response)]
        return state
    
    def rewrite_query_node(self, state: AgentState) -> AgentState:
        query = state["query"]
        
        if state.get("rewrite_count", 0) == 0:
            state["original_query"] = query
        
        prompt_text = self.prompt_service.get_query_rewrite_prompt(query)
        response = self.groq_service.llm.invoke(prompt_text)
        improved_query = response.content.strip()
        
        if len(improved_query) > 350:  
            improved_query = improved_query[:350].rsplit(' ', 1)[0]  
        
        state["query"] = improved_query
        state["rewrite_count"] = state.get("rewrite_count", 0) + 1
        
        return state
    


