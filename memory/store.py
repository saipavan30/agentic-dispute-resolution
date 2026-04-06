import json
import os

class MemoryStore:
    def __init__(self):
        self.file = "memory.json"
        if not os.path.exists(self.file):
            with open(self.file, "w") as f:
                json.dump([], f)

    def save(self, case):
        with open(self.file, "r") as f:
            data = json.load(f)

        data.append(case)

        with open(self.file, "w") as f:
            json.dump(data, f, indent=2)