# 🧠 Agentic Dispute Resolution System (LangGraph + LLM)

An end-to-end **agentic AI system for financial dispute resolution**, built using LangGraph and LLM-based reasoning with deterministic policy enforcement.

This project simulates how modern banks can automate fraud investigations while maintaining **auditability, explainability, and compliance**.

---

## 🚀 Key Features

- 🤖 **LLM-driven agent orchestration**
- 🧩 **Tool-based architecture** (transaction retrieval, fraud analysis)
- 🧠 **Hybrid decision system** (LLM + deterministic policy engine)
- 🔍 **Explainable fraud signals** (not black-box)
- 🧾 **Full audit trail** for every decision
- 👤 **Human-in-the-loop** clarification support
- 🔁 **Loop prevention** + execution guardrails
- 💾 **Persistent case storage**

---

## 🏗️ Architecture Overview
```
User Input
  ↓
LLM Planner (LangGraph)
  ↓
Tool Execution Layer
  ├── get_transaction
  └── compute_fraud_signals
  ↓
Policy Engine (Deterministic)
  ↓
Case Creation + Audit Log
```

---

## ⚙️ Tech Stack

| Layer | Tool |
|---|---|
| Agent Orchestration | LangGraph |
| LLM Reasoning | LangChain / OpenAI |
| UI | Streamlit |
| Core Logic | Python |
| Dependency Management | uv |

---

## 🧠 Core Design Principles

### 1. Separation of Concerns

| Component | Responsibility |
|---|---|
| LLM | Reasoning |
| Tools | Execution |
| Policy Engine | Decision Enforcement |

### 2. Deterministic Decision Layer

> ⚠️ The LLM does **not** make final decisions — the policy engine does.

### 3. Explainability

Each decision includes:
- Fraud signals
- Reasoning trace
- Audit logs

---

## 🔍 Fraud Signal Modeling

Instead of a black-box score, the system uses interpretable signals:

| Signal | Description |
|---|---|
| `location_mismatch` | Transaction location differs from user's home area |
| `device_anomaly` | Unrecognized or new device detected |
| `transaction_amount` | Unusually high or atypical amount |
| `user_reported_fraud` | User explicitly reports the charge |

---

## 🧪 Example Scenarios

### ✅ Approved — High Fraud Likelihood

**Input:**
```
I want to dispute a $120 Uber charge from March 28 in New York.
I live in New Jersey and I was not in New York. I don't recognize the device.
```

**Result:**
```json
{
  "decision": "APPROVED",
  "reason": "High fraud likelihood",
  "explanation": ["location_mismatch", "new_device"]
}
```

---

### ❌ Rejected — Low Fraud Risk

**Input:**
```
I was in New York that day and used my phone.
Just want to double check the charge.
```

**Result:**
```json
{
  "decision": "REJECTED",
  "reason": "Low fraud risk"
}
```

---

### ⚖️ Escalated — Requires Manual Review

**Input:**
```
I want to dispute a $1500 electronics purchase.
Not sure if someone else used my card.
```

**Result:**
```json
{
  "decision": "REVIEW",
  "reason": "High value transaction"
}
```

---

## ▶️ How to Run

### 1. Install dependencies
```bash
uv sync
```

### 2. Add your API key

Create a `.env` file in the project root:
```env
OPENAI_API_KEY=your_key_here
```

### 3. Launch the app
```bash
uv run streamlit run app/streamlit_app.py
```
