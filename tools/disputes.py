import uuid
import json

def create_case(data):
    case = {
        "case_id": str(uuid.uuid4())[:8],
        "status": "CREATED",
        "details": data
    }

    with open("cases.json", "a") as f:
        f.write(json.dumps(case) + "\n")

    return case