from typing import Annotated, Sequence, TypedDict, List, Dict
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    query: str
    intent: str
    rag_results: List[Dict]
    web_results: List[Dict]
    chat_history: List[Dict]
    session_id: str
    rewrite_count: int
    original_query: str