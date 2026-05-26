content = '''from apscheduler.schedulers.background import BackgroundScheduler
from core.monitor_engine import MonitorEngine
from core.anomaly_detector import AnomalyDetector
from core.incident_manager import IncidentManager
from storage.monitor_store import MonitorStore
from storage.history_store import HistoryStore

# Global scheduler instance
scheduler      = BackgroundScheduler()
monitor_engine = MonitorEngine()
anomaly_det    = AnomalyDetector()
incident_mgr   = IncidentManager()
monitor_store  = MonitorStore()
history_store  = HistoryStore()

# Track the last status of each monitor
# Key: monitor_id, Value: last status string
last_status = {}

def run_check_for_monitor(monitor_id: str):
    """
    Run one complete health check cycle for a single monitor.
    This function is called by APScheduler on the configured interval.

    Full cycle:
    1. Load monitor config from disk
    2. Run HTTP health check
    3. Load recent response times
    4. Run anomaly detection
    5. Save result to history
    6. If unhealthy: trigger incident management
    7. If recovered: trigger recovery notification
    8. Update last_status tracker
    """
    # Load latest config (in case it was updated)
    monitor = monitor_store.load_one(monitor_id)
    if not monitor or not monitor.active:
        return

    # Step 1: Run the health check
    result = monitor_engine.check(monitor)

    # Step 2: Get recent response times for anomaly detection
    recent_times = history_store.get_recent_response_times(monitor_id, limit=20)

    # Step 3: Run anomaly detection
    anomaly_info = anomaly_det.detect(result, recent_times)

    # If anomaly detected and status is healthy, upgrade to degraded
    if anomaly_info["is_anomaly"] and result["status"] == "healthy":
        result["status"] = "degraded"
        result["error"]  = anomaly_info["message"]

    # Step 4: Save to history
    history_store.append(monitor_id, result)

    # Step 5: Get previous status for comparison
    prev_status = last_status.get(monitor_id, "unknown")

    # Step 6: Handle based on current status
    if result["status"] in ["down", "degraded"]:
        incident_mgr.handle_failure(monitor, result, anomaly_info, prev_status)
    elif result["status"] == "healthy" and prev_status in ["down", "degraded"]:
        incident_mgr.handle_recovery(monitor, result, prev_status)

    # Step 7: Update last known status
    last_status[monitor_id] = result["status"]

def schedule_monitor(monitor):
    """
    Add a monitor to the scheduler.
    APScheduler will call run_check_for_monitor every N seconds.
    """
    job_id = f"monitor_{monitor.id}"

    # Remove existing job if it exists (for updates)
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)

    scheduler.add_job(
        func            = run_check_for_monitor,
        trigger         = "interval",
        seconds         = monitor.interval,
        id              = job_id,
        args            = [monitor.id],
        replace_existing= True
    )
    print(f"[Scheduler] Scheduled monitor: {monitor.name} every {monitor.interval}s")

def unschedule_monitor(monitor_id: str):
    """Remove a monitor from the scheduler."""
    job_id = f"monitor_{monitor_id}"
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)
        print(f"[Scheduler] Removed monitor: {monitor_id}")

def start_scheduler():
    """
    Start the background scheduler and load all existing monitors.
    Called once when FastAPI starts up.
    """
    monitors = monitor_store.load_all()
    for monitor in monitors:
        if monitor.active:
            schedule_monitor(monitor)

    scheduler.start()
    print(f"[Scheduler] Started with {len(monitors)} monitors")

def stop_scheduler():
    """Stop the scheduler gracefully."""
    scheduler.shutdown()
    print("[Scheduler] Stopped")
'''

with open('scheduler.py', 'w') as f:
    f.write(content)
print('scheduler.py created')