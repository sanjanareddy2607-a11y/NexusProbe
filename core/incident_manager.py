import json
import os
from datetime import datetime
from models.incident import Incident
from core.analyzer import AIAnalyzer
from core.alert_router import AlertRouter

INCIDENTS_FILE = "data/incidents.json"


class IncidentManager:

    def __init__(self):
        self.analyzer     = AIAnalyzer()
        self.alert_router = AlertRouter()
        os.makedirs("data", exist_ok=True)

    def handle_failure(self, monitor, check_result: dict, anomaly_info: dict, previous_status: str) -> dict:
        print("[IncidentManager] Handling failure for " + monitor.name)

        # Check if there is already an open incident for this monitor
        # If yes, do NOT create a new one or send another email
        if self._has_open_incident(monitor.id):
            print("[IncidentManager] Already has open incident - skipping duplicate")
            return {}

        print("[IncidentManager] New incident detected - running AI analysis")
        analysis = self.analyzer.analyze(monitor, check_result, anomaly_info)

        incident = Incident(
            monitor_id       = monitor.id,
            monitor_name     = monitor.name,
            url              = monitor.url,
            status_code      = check_result.get("status_code", 0),
            error_message    = check_result.get("error", "Unknown error"),
            response_time_ms = check_result.get("response_time_ms", 0),
            severity         = analysis.get("severity", 5),
            root_cause       = analysis.get("root_cause", ""),
            fix_suggestion   = analysis.get("fix_suggestion", ""),
        )

        self._save_incident(incident)
        print("[IncidentManager] Sending alert email")
        self.alert_router.send_incident_alert(monitor, check_result, analysis)

        return incident.to_dict()

    def handle_recovery(self, monitor, check_result: dict, previous_status: str):
        if self._has_open_incident(monitor.id):
            print("[IncidentManager] " + monitor.name + " recovered - sending recovery alert")
            self.alert_router.send_recovery_alert(monitor, check_result)
            self._resolve_latest_incident(monitor.id)

    def get_all_incidents(self) -> list:
        return self._load_incidents()

    def get_incidents_for_monitor(self, monitor_id: str) -> list:
        all_incidents = self._load_incidents()
        return [i for i in all_incidents if i.get("monitor_id") == monitor_id]

    def _has_open_incident(self, monitor_id: str) -> bool:
        incidents = self._load_incidents()
        for inc in incidents:
            if inc.get("monitor_id") == monitor_id and inc.get("status") == "open":
                return True
        return False

    def _save_incident(self, incident: Incident):
        incidents = self._load_incidents()
        incidents.append(incident.to_dict())
        if len(incidents) > 500:
            incidents = incidents[-500:]
        with open(INCIDENTS_FILE, "w") as f:
            json.dump(incidents, f, indent=2)

    def _resolve_latest_incident(self, monitor_id: str):
        incidents = self._load_incidents()
        for inc in reversed(incidents):
            if inc.get("monitor_id") == monitor_id and inc.get("status") == "open":
                inc["status"]      = "resolved"
                inc["resolved_at"] = datetime.now().isoformat()
                break
        with open(INCIDENTS_FILE, "w") as f:
            json.dump(incidents, f, indent=2)

    def _load_incidents(self) -> list:
        if not os.path.exists(INCIDENTS_FILE):
            return []
        with open(INCIDENTS_FILE, "r") as f:
            try:
                return json.load(f)
            except Exception:
                return []