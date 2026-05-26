from apscheduler.schedulers.background import BackgroundScheduler
from core.monitor_engine import MonitorEngine
from core.anomaly_detector import AnomalyDetector
from core.incident_manager import IncidentManager
from storage.monitor_store import MonitorStore
from storage.history_store import HistoryStore

scheduler      = BackgroundScheduler()
monitor_engine = MonitorEngine()
anomaly_det    = AnomalyDetector()
incident_mgr   = IncidentManager()
monitor_store  = MonitorStore()
history_store  = HistoryStore()
last_status    = {}

def run_check_for_monitor(monitor_id):
    monitor = monitor_store.load_one(monitor_id)
    if not monitor or not monitor.active:
        return
    result       = monitor_engine.check(monitor)
    recent_times = history_store.get_recent_response_times(monitor_id, limit=20)
    anomaly_info = anomaly_det.detect(result, recent_times)
    if anomaly_info["is_anomaly"] and result["status"] == "healthy":
        result["status"] = "degraded"
        result["error"]  = anomaly_info["message"]
    history_store.append(monitor_id, result)
    prev_status = last_status.get(monitor_id, "unknown")
    if result["status"] in ["down", "degraded"]:
        incident_mgr.handle_failure(monitor, result, anomaly_info, prev_status)
    elif result["status"] == "healthy" and prev_status in ["down", "degraded"]:
        incident_mgr.handle_recovery(monitor, result, prev_status)
    last_status[monitor_id] = result["status"]

def schedule_monitor(monitor):
    job_id = "monitor_" + monitor.id
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)
    scheduler.add_job(
        func=run_check_for_monitor,
        trigger="interval",
        seconds=monitor.interval,
        id=job_id,
        args=[monitor.id],
        replace_existing=True
    )
    print("[Scheduler] Scheduled: " + monitor.name)

def unschedule_monitor(monitor_id):
    job_id = "monitor_" + monitor_id
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)

def start_scheduler():
    monitors = monitor_store.load_all()
    for monitor in monitors:
        if monitor.active:
            schedule_monitor(monitor)
    scheduler.start()
    print("[Scheduler] Started with " + str(len(monitors)) + " monitors")

def stop_scheduler():
    scheduler.shutdown()
    print("[Scheduler] Stopped")
