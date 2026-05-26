# ⚡ NexusProbe — Autonomous API Health Intelligence & Self-Healing Monitor

An AI-powered infrastructure monitoring engine that continuously watches APIs, detects failures and anomalies, performs root-cause analysis using LLMs, and automatically generates recovery suggestions, alerts, and incident reports.

Python • FastAPI • Gemini AI • Monitoring • DevOps Tooling

---

# What is NexusProbe?

NexusProbe is a backend-first autonomous API monitoring platform designed to act like an intelligent DevOps engineer for modern API infrastructure.

Instead of only checking whether an API is “up” or “down”, NexusProbe:

- continuously monitors endpoint health
- detects latency anomalies
- understands WHY failures happen using AI
- generates recovery suggestions
- auto-creates incident reports
- routes alerts instantly
- stores historical health intelligence

Example:

API crashes at 3 AM  
→ NexusProbe detects the failure automatically  
→ AI analyzes the error response  
→ Incident report is generated  
→ Recovery suggestion is created  
→ Alert email is sent within minutes  

---

# Architecture

```text
Scheduler (background monitoring loop)
        │
        ▼
MonitorEngine
        │
        ├── HTTP health checks
        ├── response time tracking
        ├── status validation
        ▼
AnomalyDetector
        │
        ├── compares against historical latency
        ├── flags abnormal degradation
        ▼
IncidentManager
        │
        ├── creates incident reports
        ├── stores incident history
        ├── triggers alert workflows
        ▼
AIAnalyzer (Gemini API)
        │
        ├── root cause analysis
        ├── severity scoring
        ├── recovery suggestions
        └── estimated recovery time
        ▼
AlertRouter
        │
        └── sends email notifications
        ▼
HistoryStore
        │
        └── persists monitoring history
        ▼
FastAPI REST API
        │
        ├── /monitors
        ├── /health/{id}
        ├── /history/{id}
        ├── /incidents
        └── /check/{id}
        ▼
Dashboard UI
```

---

# Tech Stack

| Layer | Technology |
|---|---|
| Backend framework | FastAPI + Uvicorn |
| AI / LLM | Google Gemini API |
| Monitoring engine | HTTPX |
| Alert system | Resend Email API |
| Scheduling | APScheduler / Background Tasks |
| Data persistence | JSON flat-file storage |
| Frontend | Vanilla HTML/CSS/JS |
| Deployment | Render |
| Dev Tools | Git, GitHub, Postman |

---

# Key Engineering Concepts Demonstrated

### Autonomous Monitoring Architecture
Background scheduler continuously monitors multiple endpoints with configurable intervals.

### AI-Powered Root Cause Analysis
Gemini API analyzes failures, error bodies, and response patterns to generate structured incident intelligence.

### Anomaly Detection
Detects abnormal latency spikes even when APIs technically remain online.

### Incident Management System
Automatically creates incident reports with timestamps, affected endpoints, severity scoring, and suggested fixes.

### REST API Infrastructure
Programmatic monitor management using FastAPI REST endpoints.

### Separation of Concerns
Monitoring engine, analyzers, alerting, persistence, and API layers are fully decoupled.

### Historical Intelligence
Stores health-check history for performance analysis and trend tracking.

---

# Quick Start

## 1. Clone and Setup

```bash
git clone https://github.com/YOURUSERNAME/NexusProbe.git
cd NexusProbe

python -m venv venv
```

### Windows

```bash
venv\Scripts\activate
```

### Mac/Linux

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# 2. Configure Environment Variables

Create a `.env` file:

```env
GEMINI_API_KEY=xxx

RESEND_API_KEY=xxx

EMAIL_SENDER=xxx@gmail.com

EMAIL_PASSWORD=xxx
```

---

# 3. Run

```bash
uvicorn main:app --reload
```

Open:

```text
http://localhost:8000
```

Swagger Docs:

```text
http://localhost:8000/docs
```

---

# API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/monitors` | List all monitors |
| POST | `/monitors` | Create monitor |
| DELETE | `/monitors/{id}` | Remove monitor |
| GET | `/health/{id}` | Latest health status |
| GET | `/history/{id}` | Historical monitoring data |
| GET | `/incidents` | Incident reports |
| POST | `/check/{id}` | Trigger manual health check |
| GET | `/docs` | Swagger UI |

---

# Example Request

```bash
curl -X POST http://localhost:8000/monitors \
-H "Content-Type: application/json" \
-d '{
  "name": "Production API",
  "url": "https://api.example.com/health",
  "interval": 60
}'
```

---

# Folder Structure

```text
nexusprobe/
│
├── main.py
├── scheduler.py
├── render.yaml
├── requirements.txt
│
├── core/
│   ├── monitor_engine.py
│   ├── analyzer.py
│   ├── anomaly_detector.py
│   ├── incident_manager.py
│   └── alert_router.py
│
├── models/
│   ├── monitor.py
│   └── incident.py
│
├── storage/
│   ├── monitor_store.py
│   └── history_store.py
│
├── data/
│   ├── monitors/
│   └── history/
│
└── static/
    └── index.html
```

---

# Future Roadmap

- PostgreSQL integration
- Redis-backed queue system
- Slack / Discord alert routing
- Docker deployment
- Kubernetes cluster monitoring
- AI-powered predictive outage detection
- Grafana-style analytics dashboard
- Authentication & multi-user support

---

# Resume Description

Designed and developed NexusProbe, an AI-powered autonomous API health intelligence and self-healing monitoring platform using FastAPI and Gemini AI. Built a multi-endpoint monitoring engine with anomaly detection, AI-driven root-cause analysis, automated incident management, alert routing, and historical performance tracking. Implemented REST APIs, background schedulers, and intelligent recovery suggestion systems for real-time infrastructure monitoring.

---

# Author

Built by M Sanjana Reddy  
GitHub: https://github.com/sanjanareddy2607-a11y
