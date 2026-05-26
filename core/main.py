content = '''from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
from contextlib import asynccontextmanager
import os

from storage.monitor_store  import MonitorStore
from storage.history_store  import HistoryStore
from core.monitor_engine    import MonitorEngine
from core.incident_manager  import IncidentManager
from models.monitor         import Monitor
import scheduler as sched

# ── Startup and shutdown ──
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start scheduler when server starts. Stop when server stops."""
    sched.start_scheduler()
    yield
    sched.stop_scheduler()

app = FastAPI(
    title       = "NexusProbe",
    description = "Autonomous API Health Intelligence & Self-Healing Monitor",
    version     = "1.0.0",
    lifespan    = lifespan
)

# ── Initialize stores ──
monitor_store   = MonitorStore()
history_store   = HistoryStore()
monitor_engine  = MonitorEngine()
incident_mgr    = IncidentManager()

# ── Request models ──
class CreateMonitorRequest(BaseModel):
    name:             str
    url:              str
    method:           Optional[str] = "GET"
    interval:         Optional[int] = 60
    alert_email:      Optional[str] = ""
    expected_status:  Optional[int] = 200
    timeout:          Optional[int] = 10
    headers:          Optional[dict] = {}
    body:             Optional[dict] = {}

# ── Serve dashboard ──
@app.get("/")
def serve_dashboard():
    return FileResponse("static/index.html")

# ── Monitor endpoints ──
@app.get("/monitors")
def list_monitors():
    """List all configured monitors with their latest status."""
    monitors = monitor_store.load_all()
    result   = []
    for m in monitors:
        latest = history_store.get_latest(m.id)
        result.append({
            **m.to_dict(),
            "latest_status":      latest.get("status", "unknown"),
            "latest_response_ms": latest.get("response_time_ms", 0),
            "last_checked":       latest.get("timestamp", "Never")
        })
    return JSONResponse({"monitors": result, "total": len(result)})

@app.post("/monitors")
def create_monitor(req: CreateMonitorRequest):
    """Add a new monitor. It starts checking automatically."""
    monitor = Monitor(
        name            = req.name,
        url             = req.url,
        method          = req.method,
        interval        = req.interval,
        alert_email     = req.alert_email,
        expected_status = req.expected_status,
        timeout         = req.timeout,
        headers         = req.headers,
        body            = req.body
    )
    monitor_store.save(monitor)
    sched.schedule_monitor(monitor)
    return JSONResponse({"message": "Monitor created", "monitor": monitor.to_dict()})

@app.delete("/monitors/{monitor_id}")
def delete_monitor(monitor_id: str):
    """Remove a monitor and stop checking it."""
    if not monitor_store.exists(monitor_id):
        raise HTTPException(status_code=404, detail="Monitor not found")
    monitor_store.delete(monitor_id)
    sched.unschedule_monitor(monitor_id)
    return JSONResponse({"message": f"Monitor {monitor_id} deleted"})

@app.post("/monitors/{monitor_id}/pause")
def pause_monitor(monitor_id: str):
    """Pause a monitor without deleting it."""
    monitor = monitor_store.load_one(monitor_id)
    if not monitor:
        raise HTTPException(status_code=404, detail="Monitor not found")
    monitor.active = False
    monitor_store.save(monitor)
    sched.unschedule_monitor(monitor_id)
    return JSONResponse({"message": f"Monitor {monitor_id} paused"})

@app.post("/monitors/{monitor_id}/resume")
def resume_monitor(monitor_id: str):
    """Resume a paused monitor."""
    monitor = monitor_store.load_one(monitor_id)
    if not monitor:
        raise HTTPException(status_code=404, detail="Monitor not found")
    monitor.active = True
    monitor_store.save(monitor)
    sched.schedule_monitor(monitor)
    return JSONResponse({"message": f"Monitor {monitor_id} resumed"})

# ── Health check endpoints ──
@app.post("/check/{monitor_id}")
def manual_check(monitor_id: str):
    """Manually trigger an immediate health check."""
    monitor = monitor_store.load_one(monitor_id)
    if not monitor:
        raise HTTPException(status_code=404, detail="Monitor not found")
    result = monitor_engine.check(monitor)
    history_store.append(monitor_id, result)
    return JSONResponse(result)

@app.get("/health/{monitor_id}")
def get_health(monitor_id: str):
    """Get the latest health status for a monitor."""
    if not monitor_store.exists(monitor_id):
        raise HTTPException(status_code=404, detail="Monitor not found")
    latest = history_store.get_latest(monitor_id)
    return JSONResponse(latest if latest else {"status": "No checks yet"})

# ── History endpoint ──
@app.get("/history/{monitor_id}")
def get_history(monitor_id: str, limit: int = 50):
    """Get check history for a monitor."""
    if not monitor_store.exists(monitor_id):
        raise HTTPException(status_code=404, detail="Monitor not found")
    history = history_store.get_history(monitor_id, limit=limit)
    return JSONResponse({"monitor_id": monitor_id, "history": history, "total": len(history)})

# ── Incidents endpoint ──
@app.get("/incidents")
def get_incidents(monitor_id: Optional[str] = None):
    """Get all incidents or incidents for a specific monitor."""
    if monitor_id:
        incidents = incident_mgr.get_incidents_for_monitor(monitor_id)
    else:
        incidents = incident_mgr.get_all_incidents()
    return JSONResponse({"incidents": incidents, "total": len(incidents)})

# ── Summary endpoint ──
@app.get("/summary")
def get_summary():
    """Get overall system health summary."""
    monitors = monitor_store.load_all()
    summary  = {"total": 0, "healthy": 0, "degraded": 0, "down": 0, "unknown": 0}
    for m in monitors:
        latest = history_store.get_latest(m.id)
        status = latest.get("status", "unknown")
        summary["total"] += 1
        summary[status]   = summary.get(status, 0) + 1
    incidents = incident_mgr.get_all_incidents()
    open_inc  = [i for i in incidents if i.get("status") == "open"]
    summary["open_incidents"] = len(open_inc)
    return JSONResponse(summary)

app.mount("/static", StaticFiles(directory="static"), name="static")
'''

with open('main.py', 'w') as f:
    f.write(content)
print('main.py created')

