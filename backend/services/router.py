from .types import AgentState

class RouterService:
    
    def route_by_intent(self, state: AgentState) -> str:
        return state["intent"]
    
    def route_by_relevance(self, state: AgentState) -> str:
        return "relevant" if state["intent"] == "rag" else "not_relevant"
    
    def route_after_rewrite(self, state: AgentState) -> str:
        rewrite_count = state.get("rewrite_count", 0)
        intent = state.get("intent", "")
        
        return "retry_rag" if rewrite_count == 1 and intent == "rag" else "web_search"