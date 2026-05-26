import httpx
import time
from datetime import datetime


class MonitorEngine:

    def check(self, monitor) -> dict:
        start_time = time.time()
        result = {
            "monitor_id":       monitor.id,
            "monitor_name":     monitor.name,
            "url":              monitor.url,
            "status":           "unknown",
            "status_code":      0,
            "response_time_ms": 0,
            "error":            None,
            "response_body":    "",
            "timestamp":        datetime.now().isoformat()
        }

        try:
            with httpx.Client(timeout=monitor.timeout) as client:
                if monitor.method.upper() == "POST":
                    response = client.post(
                        monitor.url,
                        json=monitor.body,
                        headers=monitor.headers
                    )
                else:
                    response = client.get(
                        monitor.url,
                        headers=monitor.headers
                    )

            elapsed_ms = (time.time() - start_time) * 1000
            result["response_time_ms"] = round(elapsed_ms, 2)
            result["status_code"]      = response.status_code

            try:
                result["response_body"] = response.text[:500]
            except Exception:
                result["response_body"] = ""

            if response.status_code == monitor.expected_status:
                if elapsed_ms > 3000:
                    result["status"] = "degraded"
                    result["error"]  = "Slow response: " + str(round(elapsed_ms)) + "ms"
                else:
                    result["status"] = "healthy"
            else:
                result["status"] = "down"
                result["error"]  = "Expected " + str(monitor.expected_status) + ", got " + str(response.status_code)

        except httpx.TimeoutException:
            elapsed_ms = (time.time() - start_time) * 1000
            result["response_time_ms"] = round(elapsed_ms, 2)
            result["status"]      = "down"
            result["error"]       = "Timed out after " + str(monitor.timeout) + "s"
            result["status_code"] = 0

        except httpx.ConnectError:
            result["status"]      = "down"
            result["error"]       = "Connection refused - server may be offline"
            result["status_code"] = 0

        except Exception as e:
            result["status"]      = "down"
            result["error"]       = "Unexpected error: " + str(e)
            result["status_code"] = 0

        print("[MonitorEngine] " + monitor.name + " - " + result["status"] + " (" + str(result["status_code"]) + ", " + str(result["response_time_ms"]) + "ms)")
        return result