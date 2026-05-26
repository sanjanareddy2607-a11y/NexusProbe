import os
import resend
from dotenv import load_dotenv

load_dotenv()

resend.api_key = os.getenv("RESEND_API_KEY")


class AlertRouter:

    def send_incident_alert(self, monitor, check_result: dict, analysis: dict):
        alert_email = monitor.alert_email or os.getenv("ALERT_EMAIL", "")
        if not alert_email:
            print("[AlertRouter] No alert email configured, skipping")
            return

        severity = analysis.get("severity", 5)
        if severity >= 8:
            sev_label = "CRITICAL"
        elif severity >= 5:
            sev_label = "HIGH"
        elif severity >= 3:
            sev_label = "MEDIUM"
        else:
            sev_label = "LOW"

        subject = "[NexusProbe] " + sev_label + " - " + monitor.name + " is " + check_result.get("status", "down").upper()

        body = "NexusProbe Incident Alert\n"
        body += "========================\n\n"
        body += "Monitor:       " + monitor.name + "\n"
        body += "URL:           " + monitor.url + "\n"
        body += "Status:        " + check_result.get("status", "unknown").upper() + "\n"
        body += "Status Code:   " + str(check_result.get("status_code", 0)) + "\n"
        body += "Response Time: " + str(check_result.get("response_time_ms", 0)) + "ms\n"
        body += "Severity:      " + str(severity) + "/10 (" + sev_label + ")\n\n"
        body += "ROOT CAUSE\n"
        body += "----------\n"
        body += analysis.get("root_cause", "Unknown") + "\n\n"
        body += "RECOMMENDED FIX\n"
        body += "---------------\n"
        body += analysis.get("fix_suggestion", "Check server logs") + "\n\n"
        body += "ESTIMATED RECOVERY\n"
        body += "------------------\n"
        body += analysis.get("estimated_recovery", "Unknown") + "\n\n"
        body += "INCIDENT SUMMARY\n"
        body += "----------------\n"
        body += analysis.get("analysis_summary", "") + "\n\n"
        body += "---\n"
        body += "Error Details: " + str(check_result.get("error", "None")) + "\n"
        body += "Detected at:   " + str(check_result.get("timestamp", "")) + "\n\n"
        body += "-- NexusProbe Autonomous Monitoring System --\n"

        try:
            params = {
                "from":    "NexusProbe <onboarding@resend.dev>",
                "to":      [alert_email],
                "subject": subject,
                "text":    body
            }
            email = resend.Emails.send(params)
            print("[AlertRouter] Alert sent to " + alert_email + " - ID: " + str(email["id"]))
        except Exception as e:
            print("[AlertRouter] Failed to send alert: " + str(e))

    def send_recovery_alert(self, monitor, check_result: dict):
        alert_email = monitor.alert_email or os.getenv("ALERT_EMAIL", "")
        if not alert_email:
            return

        subject = "[NexusProbe] RESOLVED - " + monitor.name + " is back online"

        body = "NexusProbe Recovery Alert\n"
        body += "=========================\n\n"
        body += "Good news - your monitored endpoint has recovered.\n\n"
        body += "Monitor:       " + monitor.name + "\n"
        body += "URL:           " + monitor.url + "\n"
        body += "Status:        HEALTHY\n"
        body += "Response Time: " + str(check_result.get("response_time_ms", 0)) + "ms\n"
        body += "Recovered at:  " + str(check_result.get("timestamp", "")) + "\n\n"
        body += "-- NexusProbe Autonomous Monitoring System --\n"

        try:
            params = {
                "from":    "NexusProbe <onboarding@resend.dev>",
                "to":      [alert_email],
                "subject": subject,
                "text":    body
            }
            resend.Emails.send(params)
            print("[AlertRouter] Recovery alert sent to " + alert_email)
        except Exception as e:
            print("[AlertRouter] Failed to send recovery alert: " + str(e))