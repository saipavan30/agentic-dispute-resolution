def compute_fraud_signals(txn, user_message=""):
    user_message = user_message.lower()

    signals = {
        # If user says they WERE there → override mismatch
        "location_mismatch": txn["location"] != txn["user_home"]
            and "i was in" not in user_message,

        # If user says they used their device → override
        "new_device": txn["device"] == "unknown"
            and "used my phone" not in user_message
    }

    # Add explicit fraud claim signal
    signals["user_claims_fraud"] = (
        "didn't make" in user_message or
        "not me" in user_message or
        "fraud" in user_message
    )

    score = sum(signals.values()) / len(signals)

    return {
        "signals": signals,
        "score": round(score, 2)
    }