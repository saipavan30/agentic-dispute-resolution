class PolicyEngine:
    def evaluate(self, txn, fraud_data):
        score = fraud_data["score"]

        if score >= 0.6:
            return {
                "decision": "APPROVED",
                "reason": "High fraud likelihood",
                "explanation": [
                    k for k, v in fraud_data["signals"].items() if v
                ]
            }

        if txn["amount"] > 1000:
            return {
                "decision": "REVIEW",
                "reason": "High value transaction",
                "explanation": ["High transaction amount"]
            }

        return {
            "decision": "REJECTED",
            "reason": "Low fraud risk",
            "explanation": ["No significant fraud signals"]
        }