from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
from contextlib import asynccontextmanager

from storage.monitor_store import MonitorStore
from storage.history_store import HistoryStore
from core.monitor_engine   import MonitorEngine
from core.incident_manager import IncidentManager
from models.monitor        import Monitor
import scheduler as sched

@asynccontextmanager
async def lifespan(app):
    sched.start_scheduler()
    yield
    sched.stop_scheduler()

app = FastAPI(
    title="NexusProbe",
    description="Autonomous API Health Intelligence Engine",
    version="1.0.0",
    lifespan=lifespan
)

monitor_store  = MonitorStore()
history_store  = HistoryStore()
monitor_engine = MonitorEngine()
incident_mgr   = IncidentManager()

class CreateMonitorRequest(BaseModel):
    name:            str
    url:             str
    method:          Optional[str] = "GET"
    interval:        Optional[int] = 60
    alert_email:     Optional[str] = ""
    expected_status: Optional[int] = 200
    timeout:         Optional[int] = 10
    headers:         Optional[dict] = {}
    body:            Optional[dict] = {}

@app.get("/")
def serve_dashboard():
    return FileResponse("static/index.html")

@app.get("/monitors")
def list_monitors():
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
    if not monitor_store.exists(monitor_id):
        raise HTTPException(status_code=404, detail="Monitor not found")
    monitor_store.delete(monitor_id)
    sched.unschedule_monitor(monitor_id)
    return JSONResponse({"message": "Monitor deleted"})

@app.post("/monitors/{monitor_id}/pause")
def pause_monitor(monitor_id: str):
    monitor = monitor_store.load_one(monitor_id)
    if not monitor:
        raise HTTPException(status_code=404, detail="Monitor not found")
    monitor.active = False
    monitor_store.save(monitor)
    sched.unschedule_monitor(monitor_id)
    return JSONResponse({"message": "Monitor paused"})

@app.post("/monitors/{monitor_id}/resume")
def resume_monitor(monitor_id: str):
    monitor = monitor_store.load_one(monitor_id)
    if not monitor:
        raise HTTPException(status_code=404, detail="Monitor not found")
    monitor.active = True
    monitor_store.save(monitor)
    sched.schedule_monitor(monitor)
    return JSONResponse({"message": "Monitor resumed"})

@app.post("/check/{monitor_id}")
def manual_check(monitor_id: str):
    monitor = monitor_store.load_one(monitor_id)
    if not monitor:
        raise HTTPException(status_code=404, detail="Monitor not found")
    result = monitor_engine.check(monitor)
    history_store.append(monitor_id, result)
    return JSONResponse(result)

@app.get("/health/{monitor_id}")
def get_health(monitor_id: str):
    if not monitor_store.exists(monitor_id):
        raise HTTPException(status_code=404, detail="Monitor not found")
    latest = history_store.get_latest(monitor_id)
    return JSONResponse(latest if latest else {"status": "No checks yet"})

@app.get("/history/{monitor_id}")
def get_history(monitor_id: str, limit: int = 50):
    if not monitor_store.exists(monitor_id):
        raise HTTPException(status_code=404, detail="Monitor not found")
    history = history_store.get_history(monitor_id, limit=limit)
    return JSONResponse({"monitor_id": monitor_id, "history": history, "total": len(history)})

@app.get("/incidents")
def get_incidents(monitor_id: Optional[str] = None):
    if monitor_id:
        incidents = incident_mgr.get_incidents_for_monitor(monitor_id)
    else:
        incidents = incident_mgr.get_all_incidents()
    return JSONResponse({"incidents": incidents, "total": len(incidents)})

@app.get("/summary")
def get_summary():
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