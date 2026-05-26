from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Incident:

    monitor_id:       str
    monitor_name:     str
    url:              str
    status_code:      int
    error_message:    str
    response_time_ms: float
    severity:         int  = 5
    root_cause:       str  = ""
    fix_suggestion:   str  = ""
    status:           str  = "open"
    created_at:       str  = field(default_factory=lambda: datetime.now().isoformat())
    resolved_at:      str  = ""
    id:               str  = field(default_factory=lambda: "inc_" + datetime.now().strftime("%Y%m%d_%H%M%S"))

    def to_dict(self) -> dict:
        return {
            "id":               self.id,
            "monitor_id":       self.monitor_id,
            "monitor_name":     self.monitor_name,
            "url":              self.url,
            "status_code":      self.status_code,
            "error_message":    self.error_message,
            "response_time_ms": self.response_time_ms,
            "severity":         self.severity,
            "root_cause":       self.root_cause,
            "fix_suggestion":   self.fix_suggestion,
            "estimated_recovery": getattr(self, "estimated_recovery", "Unknown"),
            "status":           self.status,
            "created_at":       self.created_at,
            "resolved_at":      self.resolved_at
        }