import json
import os
from models.monitor import Monitor

MONITORS_DIR = "data/monitors"

class MonitorStore:
    """
    Handles saving and loading Monitor configs to/from disk.
    
    Each monitor is stored as its own JSON file:
        data/monitors/abc12345.json
    
    Why separate files instead of one big file?
    Easier to add/remove individual monitors without
    risking corruption of the entire dataset.
    """

    def __init__(self):
        os.makedirs(MONITORS_DIR, exist_ok=True)

    def save(self, monitor: Monitor):
        """Save a monitor config to disk."""
        path = f"{MONITORS_DIR}/{monitor.id}.json"
        with open(path, "w") as f:
            json.dump(monitor.to_dict(), f, indent=2)

    def load_all(self) -> list:
        """Load all monitor configs from disk."""
        monitors = []
        for filename in os.listdir(MONITORS_DIR):
            if filename.endswith(".json"):
                path = f"{MONITORS_DIR}/{filename}"
                with open(path, "r") as f:
                    try:
                        data    = json.load(f)
                        monitor = Monitor.from_dict(data)
                        monitors.append(monitor)
                    except Exception as e:
                        print(f"Error loading monitor {filename}: {e}")
        return monitors

    def load_one(self, monitor_id: str):
        """Load a single monitor by ID."""
        path = f"{MONITORS_DIR}/{monitor_id}.json"
        if not os.path.exists(path):
            return None
        with open(path, "r") as f:
            data = json.load(f)
        return Monitor.from_dict(data)

    def delete(self, monitor_id: str) -> bool:
        """Delete a monitor config file."""
        path = f"{MONITORS_DIR}/{monitor_id}.json"
        if os.path.exists(path):
            os.remove(path)
            return True
        return False

    def exists(self, monitor_id: str) -> bool:
        return os.path.exists(f"{MONITORS_DIR}/{monitor_id}.json")
