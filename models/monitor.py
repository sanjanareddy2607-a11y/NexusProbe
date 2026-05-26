from dataclasses import dataclass, field
from typing import Optional
import uuid
from datetime import datetime

@dataclass
class Monitor:
    """
    Represents one API endpoint being monitored.
    
    Example:
        Monitor(
            name="GitHub API",
            url="https://api.github.com",
            method="GET",
            interval=60,
            alert_email="you@gmail.com"
        )
    """
    name:          str                    # Human readable name
    url:           str                    # The endpoint URL to check
    method:        str         = "GET"    # HTTP method: GET, POST, etc
    interval:      int         = 60       # Check every N seconds
    alert_email:   str         = ""       # Where to send alerts
    headers:       dict        = field(default_factory=dict)   # Custom headers
    body:          dict        = field(default_factory=dict)   # Request body for POST
    expected_status: int       = 200      # What status code means healthy
    timeout:       int         = 10       # Seconds before giving up
    id:            str         = field(default_factory=lambda: str(uuid.uuid4())[:8])
    created_at:    str         = field(default_factory=lambda: datetime.now().isoformat())
    active:        bool        = True     # Whether this monitor is running

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON storage."""
        return {
            "id":              self.id,
            "name":            self.name,
            "url":             self.url,
            "method":          self.method,
            "interval":        self.interval,
            "alert_email":     self.alert_email,
            "headers":         self.headers,
            "body":            self.body,
            "expected_status": self.expected_status,
            "timeout":         self.timeout,
            "created_at":      self.created_at,
            "active":          self.active
        }

    @staticmethod
    def from_dict(data: dict) -> "Monitor":
        """Create a Monitor object from a dictionary (loaded from JSON)."""
        return Monitor(
            id             = data.get("id", str(uuid.uuid4())[:8]),
            name           = data.get("name", "Unnamed"),
            url            = data.get("url", ""),
            method         = data.get("method", "GET"),
            interval       = data.get("interval", 60),
            alert_email    = data.get("alert_email", ""),
            headers        = data.get("headers", {}),
            body           = data.get("body", {}),
            expected_status= data.get("expected_status", 200),
            timeout        = data.get("timeout", 10),
            created_at     = data.get("created_at", datetime.now().isoformat()),
            active         = data.get("active", True)
        )
