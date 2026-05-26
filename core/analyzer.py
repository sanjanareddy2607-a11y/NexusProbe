import os
from google import genai
from dotenv import load_dotenv

load_dotenv()


class AIAnalyzer:

    def __init__(self):
        self.client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    def analyze(self, monitor, check_result: dict, anomaly_info: dict) -> dict:
        prompt = """You are a senior DevOps engineer and API reliability expert.
An API endpoint has failed or degraded. Analyze the situation and provide actionable insights.

== MONITOR DETAILS ==
Name:            """ + monitor.name + """
URL:             """ + monitor.url + """
Method:          """ + monitor.method + """
Expected Status: """ + str(monitor.expected_status) + """

== FAILURE DETAILS ==
Actual Status Code:  """ + str(check_result.get("status_code", "No response")) + """
Health Status:       """ + str(check_result.get("status", "unknown")) + """
Response Time:       """ + str(check_result.get("response_time_ms", 0)) + """ms
Error Message:       """ + str(check_result.get("error", "None")) + """
Response Body:       """ + str(check_result.get("response_body", "Empty"))[:300] + """

== PERFORMANCE ANOMALY ==
Is Anomaly:    """ + str(anomaly_info.get("is_anomaly", False)) + """
Average Time:  """ + str(anomaly_info.get("average_ms", 0)) + """ms
Latest Time:   """ + str(anomaly_info.get("latest_ms", 0)) + """ms
""" + str(anomaly_info.get("message", "")) + """

Respond in this EXACT format with no extra text:
SEVERITY: [number 1-10 where 10 is complete outage]
ROOT_CAUSE: [1-2 sentences explaining the most likely technical reason for this failure]
FIX: [2-3 specific actionable steps to resolve this issue]
RECOVERY: [estimated time to fix, e.g. 5-10 minutes or 1-2 hours]
SUMMARY: [one paragraph professional incident summary suitable for a status page]"""

        try:
            response = self.client.models.generate_content(
                model    = "gemini-1.5-flash",
                contents = prompt
            )
            raw = response.text
            return self._parse_response(raw)

        except Exception as e:
            return {
                "severity":           5,
                "root_cause":         "API returned " + str(check_result.get("status_code")) + " - " + str(check_result.get("error", "Unknown error")),
                "fix_suggestion":     "Check server logs, verify endpoint is accessible, check for recent deployments",
                "estimated_recovery": "Unknown",
                "analysis_summary":   "Automated analysis unavailable: " + str(e)
            }

    def _parse_response(self, raw: str) -> dict:
        result = {
            "severity":           5,
            "root_cause":         "",
            "fix_suggestion":     "",
            "estimated_recovery": "",
            "analysis_summary":   ""
        }

        lines = raw.strip().split("\n")
        for line in lines:
            line = line.strip()
            if line.startswith("SEVERITY:"):
                try:
                    result["severity"] = int(line.replace("SEVERITY:", "").strip())
                except Exception:
                    result["severity"] = 5
            elif line.startswith("ROOT_CAUSE:"):
                result["root_cause"] = line.replace("ROOT_CAUSE:", "").strip()
            elif line.startswith("FIX:"):
                result["fix_suggestion"] = line.replace("FIX:", "").strip()
            elif line.startswith("RECOVERY:"):
                result["estimated_recovery"] = line.replace("RECOVERY:", "").strip()
            elif line.startswith("SUMMARY:"):
                result["analysis_summary"] = line.replace("SUMMARY:", "").strip()

        return result