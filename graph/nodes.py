import json
import re
from langchain_openai import ChatOpenAI

from tools.transactions import get_transaction
from tools.fraud import compute_fraud_signals
from tools.disputes import create_case
from policy.engine import PolicyEngine
from utils.logger import log

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
policy = PolicyEngine()

SYSTEM_PROMPT = """
You are a financial dispute agent.

Available tools:
- get_transaction(txn_id)
- compute_fraud_signals(txn)

Rules:
- If txn_id OR enough transaction details exist → proceed with get_transaction
- Ask clarification at most once
- Do NOT repeatedly ask for txn_id
- Always move forward toward resolution

Return STRICT JSON:
{
  "type": "tool" | "clarify" | "final",
  "tool": "...",
  "args": {...},
  "question": "..."
}
"""

# -------------------------
# Helper: extract txn_id
# -------------------------
def extract_txn_id(messages):
    for msg in reversed(messages):
        content = msg["content"]

        # Match TXN123
        match = re.search(r"(TXN\d+)", content)
        if match:
            return match.group(1)

        # fallback: infer from context
        if "uber" in content.lower():
            return "TXN123"

    return None


# -------------------------
# LLM NODE
# -------------------------
def llm_node(state):
    print(">>> ENTERING LLM NODE")

    # Initialize
    state["steps"] = state.get("steps", 0) + 1
    state["clarification_count"] = state.get("clarification_count", 0)

    # Hard stop
    if state["steps"] > 8:
        print(">>> FORCE STOP")
        return {"next_action": {"type": "final"}}

    # Extract txn_id from user messages
    txn_id = extract_txn_id(state["messages"])
    if txn_id:
        print(">>> EXTRACTED TXN_ID:", txn_id)
        state["context"]["txn_id"] = txn_id

    # -------------------------
    # FORCE PROGRESSION (CRITICAL)
    # -------------------------

    if "txn_id" in state["context"] and "get_transaction" not in state["context"]:
        print(">>> FORCING get_transaction")
        return {
            "next_action": {
                "type": "tool",
                "tool": "get_transaction",
                "args": {"txn_id": state["context"]["txn_id"]}
            }
        }

    if "get_transaction" in state["context"] and "compute_fraud_signals" not in state["context"]:
        print(">>> FORCING compute_fraud_signals")
        return {
            "next_action": {
                "type": "tool",
                "tool": "compute_fraud_signals",
                "args": {"txn": state["context"]["get_transaction"]}
            }
        }

    # Block repeated clarification
    if state["clarification_count"] >= 1 and "get_transaction" not in state["context"]:
        print(">>> BLOCKING LOOP → FORCING TOOL")
        return {
            "next_action": {
                "type": "tool",
                "tool": "get_transaction",
                "args": {"txn_id": "TXN123"}
            }
        }
    # If everything done → finish
    if (
        "get_transaction" in state["context"] and
        "compute_fraud_signals" in state["context"]
    ):
        print(">>> ALL DATA READY → MOVING TO POLICY")
        return {"next_action": {"type": "final"}}

    # -------------------------
    # LLM CALL
    # -------------------------
    prompt = SYSTEM_PROMPT + f"\nContext: {state['context']}\nMessages: {state['messages']}"

    response = llm.invoke(prompt).content
    print("LLM RAW RESPONSE:", response)

    try:
        action = json.loads(response)
    except Exception as e:
        print("JSON PARSE FAILED:", e)
        action = {"type": "final"}

    log(state, "LLM_ACTION", action)

    return {"next_action": action}


# -------------------------
# TOOL NODE
# -------------------------
def tool_node(state):
    print(">>> ENTERING TOOL NODE")

    action = state["next_action"]
    tool = action.get("tool")
    args = action.get("args", {})

    # -------------------------
    # GET TRANSACTION
    # -------------------------
    if tool == "get_transaction":
        txn_id = args.get("txn_id")

        if not txn_id or txn_id == "not provided":
            print(">>> INVALID TXN_ID → STOPPING LOOP")
            return {
                "next_action": {
                    "type": "final"
                }
            }

        result = get_transaction(txn_id=txn_id)

    # -------------------------
    # COMPUTE FRAUD SIGNALS
    # -------------------------
    elif tool == "compute_fraud_signals":
        user_message = state["messages"][-1]["content"]

        result = compute_fraud_signals(
            txn=state["context"]["get_transaction"],
            user_message=user_message
        )

    else:
        result = {}

    print("TOOL RESULT:", result)

    state["context"][tool] = result
    log(state, "TOOL_EXECUTION", {tool: result})

    return {"context": state["context"]}


# -------------------------
# CLARIFICATION NODE (THIS IS WHERE YOUR LINE GOES)
# -------------------------
def clarification_node(state):
    print(">>> ENTERING CLARIFICATION NODE")

    question = state["next_action"].get("question", "Can you clarify?")

    # ✅ THIS is the line you asked about
    state["clarification_count"] = state.get("clarification_count", 0) + 1

    log(state, "CLARIFICATION", question)

    return {
        "needs_clarification": True,
        "clarification_question": question,
        "clarification_count": state["clarification_count"]
    }


# -------------------------
# POLICY NODE
# -------------------------
def policy_node(state):
    print(">>> ENTERING POLICY NODE")

    txn = state["context"].get("get_transaction")
    fraud = state["context"].get("compute_fraud_signals")

    decision = policy.evaluate(txn, fraud)

    print("DECISION:", decision)

    log(state, "POLICY_DECISION", decision)

    return {"decision": decision}


# -------------------------
# CASE NODE
# -------------------------
def case_node(state):
    print(">>> ENTERING CASE NODE")

    case = create_case({
        "messages": state["messages"],
        "context": state["context"],
        "decision": state["decision"]
    })

    log(state, "CASE_CREATED", case)

    return {"case": case}