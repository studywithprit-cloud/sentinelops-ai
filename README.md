# SentinelOps

Drive a simulated robot one step at a time and inspect how the controller responds to changes in state.

**Python · FastAPI · JavaScript**

## How it works

The simulator updates the robot state, the decision engine selects actions, and the backend records events. The dashboard reads state and sends actions through the API.

![SentinelOps dashboard during a simulation](docs/dashboard_simulation.png)

## Run locally

Use a Python virtual environment. Before opening the dashboard, change `API_BASE` in `frontend/index.html` to `http://127.0.0.1:8000`. Allow `http://127.0.0.1:8080` in `ALLOWED_ORIGINS`.

```powershell
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In a second terminal, start at the repository root.

```powershell
python -m http.server 8080 --bind 127.0.0.1 --directory frontend
```

## What to check

Open `/docs` on the API server. Compare `GET /robot/state` before and after `POST /simulate/step`, then inspect the event log.

## Scope and limitations

The dashboard ships with a hosted API reference. Keep this simulation disconnected from physical machinery.
