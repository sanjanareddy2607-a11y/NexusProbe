class AnomalyDetector:

    def detect(self, latest_result: dict, recent_times: list) -> dict:
        latest_ms = latest_result.get("response_time_ms", 0)

        if len(recent_times) < 5:
            return {
                "is_anomaly": False,
                "message":    "Not enough history for anomaly detection",
                "average_ms": 0,
                "latest_ms":  latest_ms,
                "multiplier": 0
            }

        average_ms = sum(recent_times) / len(recent_times)

        if average_ms == 0:
            return {
                "is_anomaly": False,
                "message":    "Average response time is zero",
                "average_ms": 0,
                "latest_ms":  latest_ms,
                "multiplier": 0
            }

        multiplier = latest_ms / average_ms
        is_anomaly = multiplier > 2.0 and latest_ms > 1000

        if is_anomaly:
            msg = "Response time is " + str(round(multiplier, 1)) + "x above average (" + str(round(latest_ms)) + "ms vs avg " + str(round(average_ms)) + "ms)"
        else:
            msg = "Response time within normal range"

        return {
            "is_anomaly": is_anomaly,
            "average_ms": round(average_ms, 2),
            "latest_ms":  round(latest_ms, 2),
            "multiplier": round(multiplier, 2),
            "message":    msg
        }