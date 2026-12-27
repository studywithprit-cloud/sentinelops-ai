# SentinelOps

Drive a simulated robot one step at a time and inspect how the controller responds to changes in state.

**Python · FastAPI · JavaScript**

## How it works

The simulator updates the robot state, the decision engine selects actions, and the backend records events. The dashboard reads state and sends actions through the API.

![SentinelOps dashboard during a simulation](docs/dashboard_simulation.png)

## Run locally

Use Python 3.11 in a virtual environment. The API serves the dashboard from the same address.

    python -m pip install -r requirements-dev.txt
    python -m unittest discover -s tests
    python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000

Open [the dashboard](http://127.0.0.1:8000/dashboard) and choose **Start patrol**, then **Simulate Next Step**. Check that the state, latest decision and timestamps update. Start patrol assigns a task. Reset simulation clears only your own robot and logs. Sessions use an HTTP-only cookie and expire after 30 idle minutes or server restart. The single worker keeps up to 128 sessions with 100 entries per log. Clients must keep cookies between API calls. Use a single worker, synthetic tasks and no real robot or personal data.

## What to check

Open `/docs` on the API server. Compare `GET /robot/state` before and after `POST /simulate/step`, then inspect the event log.

## Scope and limitations

The dashboard connects to the API on the same origin. Keep this simulation disconnected from physical machinery.

## Limit event and decision history responses

Append ?limit=10 to /logs/events or /logs/decisions to show the latest ten entries in chronological order. Accepted limits range from 1 to 1000.
