from typing import TypedDict, List, Dict, Any

class AgentState(TypedDict):
    messages: List[Dict[str, str]]
    context: Dict[str, Any]
    next_action: Dict[str, Any]
    decision: Dict[str, Any]
    case: Dict[str, Any]
    audit_log: List[Dict[str, Any]]
    needs_clarification: bool
    clarification_question: str
    clarification_count: int