def log(state, step, data):
    print(f"[AUDIT] {step}: {data}")  # terminal
    state["audit_log"].append({
        "step": step,
        "data": data
    })
    return state