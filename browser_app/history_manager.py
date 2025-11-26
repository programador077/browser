import json
import os
from datetime import datetime

class HistoryManager:
    def __init__(self, filepath="history.json"):
        self.filepath = filepath
        self.history = self.load_history()

    def load_history(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []

    def add_entry(self, url, title, category="Uncategorized"):
        entry = {
            "url": url,
            "title": title,
            "category": category,
            "timestamp": datetime.now().isoformat()
        }
        self.history.append(entry)
        self.save_history()

    def save_history(self):
        with open(self.filepath, 'w') as f:
            json.dump(self.history, f, indent=4)

    def get_history(self):
        return self.history
