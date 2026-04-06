import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
from graph.graph import build_graph
from memory.store import MemoryStore

st.set_page_config(page_title="Agentic Dispute Resolution", layout="wide")

st.title("Agentic Dispute Resolution System")

# Initialize graph + memory
graph = build_graph()
memory = MemoryStore()

# Session state for multi-step interaction
if "pending_state" not in st.session_state:
    st.session_state.pending_state = None

if "final_result" not in st.session_state:
    st.session_state.final_result = None

# --- USER INPUT ---
user_input = st.text_input("Describe your dispute:")

# --- INITIAL SUBMISSION ---
if st.button("Submit") and user_input.strip():
    st.session_state.final_result = None  # reset previous result

    try:
        result = graph.invoke({
            "messages": [{"role": "user", "content": user_input}],
            "context": {},
            "audit_log": [],
            "needs_clarification": False,
            "steps": 0,
            "clarification_count": 0
        })

        # If clarification needed → pause execution
        if result.get("needs_clarification"):
            st.session_state.pending_state = result
        else:
            st.session_state.pending_state = None
            st.session_state.final_result = result

    except Exception as e:
        st.error(f"Error: {str(e)}")

# --- CLARIFICATION HANDLING ---
if st.session_state.pending_state:
    state = st.session_state.pending_state
    question = state.get("clarification_question", "Need more info")

    st.warning("Agent needs more information:")
    st.write(question)

    user_answer = st.text_input("Your response:")

    if st.button("Continue") and user_answer.strip():
        try:
            # Append user response
            state["messages"].append({
                "role": "user",
                "content": user_answer
            })

            state["needs_clarification"] = False

            result = graph.invoke(state)

            # Check if still needs clarification (rare but possible)
            if result.get("needs_clarification"):
                st.session_state.pending_state = result
            else:
                st.session_state.pending_state = None
                st.session_state.final_result = result

        except Exception as e:
            st.error(f"Error during continuation: {str(e)}")

# --- FINAL RESULT DISPLAY ---
if st.session_state.final_result:
    result = st.session_state.final_result

    st.success("Execution complete")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Decision")
        st.json(result.get("decision", {}))

        st.subheader("Explanation")
        explanation = result.get("decision", {}).get("explanation", [])
        for item in explanation:
            st.write(f"- {item}")

    with col2:
        st.subheader("Case Details")
        st.json(result.get("case", {}))

    # --- AUDIT TRAIL ---
    st.subheader("Audit Trail")

    audit_log = result.get("audit_log", [])

    if not audit_log:
        st.info("No audit logs found")
    else:
        for step in audit_log:
            st.markdown(f"**{step['step']}**")
            st.json(step["data"])