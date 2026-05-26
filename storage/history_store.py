import json
import os
from datetime import datetime

HISTORY_DIR = "data/history"
MAX_HISTORY = 100


class HistoryStore:

    def __init__(self):
        os.makedirs(HISTORY_DIR, exist_ok=True)

    def append(self, monitor_id: str, check_result: dict):
        path    = f"{HISTORY_DIR}/{monitor_id}.json"
        history = self._load_raw(path)
        check_result["timestamp"] = datetime.now().isoformat()
        history.append(check_result)
        if len(history) > MAX_HISTORY:
            history = history[-MAX_HISTORY:]
        with open(path, "w") as f:
            json.dump(history, f, indent=2)

    def get_history(self, monitor_id: str, limit: int = 50) -> list:
        path    = f"{HISTORY_DIR}/{monitor_id}.json"
        history = self._load_raw(path)
        return history[-limit:]

    def get_recent_response_times(self, monitor_id: str, limit: int = 20) -> list:
        history = self.get_history(monitor_id, limit)
        return [
            entry["response_time_ms"]
            for entry in history
            if "response_time_ms" in entry and entry["response_time_ms"] > 0
        ]

    def get_latest(self, monitor_id: str) -> dict:
        history = self.get_history(monitor_id, 1)
        return history[-1] if history else {}

    def _load_raw(self, path: str) -> list:
        if not os.path.exists(path):
            return []
        with open(path, "r") as f:
            try:
                return json.load(f)
            except Exception:
                return []
