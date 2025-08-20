from typing import List, Dict
from langgraph.graph import END, START, StateGraph
from langchain_core.messages import HumanMessage
from .nodes import AgentNodes
from .types import AgentState
from .router import RouterService

class AgentService:
    def __init__(self):
        self.nodes = AgentNodes()
        self.router_service = RouterService()
        
        self.graph = self._build_graph()
    
    def _build_graph(self):
        workflow = StateGraph(AgentState)
    
        workflow.add_node("classify_intent", self.nodes.classify_intent_node)
        workflow.add_node("handle_greeting", self.nodes.handle_greeting_node)
        workflow.add_node("rag_search", self.nodes.rag_search_node)
        workflow.add_node("grade_documents", self.nodes.grade_documents_node)
        workflow.add_node("rewrite_query", self.nodes.rewrite_query_node)
        workflow.add_node("web_search", self.nodes.web_search_node)
        workflow.add_node("generate_response", self.nodes.generate_response_node)
        
        workflow.add_edge(START, "classify_intent")
        
        workflow.add_conditional_edges(
            "classify_intent",
            self.router_service.route_by_intent,
            {
                "greeting": "handle_greeting",
                "rag": "rag_search",
                "web_search": "web_search"
            }
        )
        
        workflow.add_edge("handle_greeting", END)
        
        workflow.add_edge("rag_search", "grade_documents")
        
        workflow.add_conditional_edges(
            "grade_documents",
            self.router_service.route_by_relevance,
            {
                "relevant": "generate_response",
                "not_relevant": "rewrite_query"
            }
        )
        
        workflow.add_conditional_edges(
            "rewrite_query",
            self.router_service.route_after_rewrite,
            {
                "retry_rag": "rag_search",
                "web_search": "web_search"
            }
        )
        
        workflow.add_edge("web_search", "generate_response")
        
        workflow.add_edge("generate_response", END)
        
        return workflow.compile()

    async def process_message(self, query: str, session_id: str, chat_history: List[Dict] = None, document_ids: list = None) -> Dict:
        try:
            initial_state = {
                "messages": [HumanMessage(content=query)],
                "query": query,
                "intent": "",
                "rag_results": [],
                "web_results": [],
                "chat_history": chat_history or [],
                "session_id": session_id,
                "rewrite_count": 0,
                "original_query": query,
                "document_ids": document_ids or []
            }
            result = self.graph.invoke(initial_state)
            response_message = result["messages"][-1]
            response_content = response_message.content
            message_type = result.get("intent", "general")
            if message_type not in ["greeting", "rag", "web_search"]:
                message_type = "general"
            return {
                "response": response_content,
                "message_type": message_type,
                "rag_results": result.get("rag_results", []),
                "web_results": result.get("web_results", [])
            }
        except Exception:
            return {
                "response": "I'm sorry, I encountered an error while processing your message. Please try again.",
                "message_type": "error",
                "rag_results": [],
                "web_results": []
            }