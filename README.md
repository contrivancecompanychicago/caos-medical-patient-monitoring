# CAOS Medical Patient Monitoring System

PIRDDIIQ Lab × Temple of TRANCE Health App | v0.1.0

**UNVALIDATED DEVELOPMENT SCAFFOLD — SYNTHETIC DATA ONLY. NOT FOR DIAGNOSIS,
CLINICAL CARE, REAL PATIENT MONITORING OR EMERGENCY RESPONSE.**

This standalone FastAPI prototype explores telemetry ingestion and event handling.
It does not connect to the Temple of TRANCE app, wearables or clinical systems.
The existing caosemantics.py is preserved as unrelated legacy content.

## Local development (Python 3.11)

```sh
python3.11 -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
set -a; . ./.env.example; set +a
uvicorn app.main:app --host 127.0.0.1 --workers 1
pytest -q
ruff check app tests
```

Environment variables are read at app creation; .env.example is a shell template,
not automatically loaded. See /docs for API schema.

| Method | Path | Purpose |
|---|---|---|
| GET | /health | Liveness |
| GET | /ready | Audit path check |
| POST | /api/v1/telemetry | Validate and accept synthetic sample |
| GET | /api/v1/alerts/active | Latest demonstration alerts per stream |
| WS | /ws/telemetry | Live accepted events, best effort |

```sh
curl -X POST http://127.0.0.1:8000/api/v1/telemetry \
  -H 'Content-Type: application/json' \
  -d '{"synthetic":true,"stream_id":"SIM-1","heart_rate_bpm":251,"spo2_percent":24}'
```

Artificial rules default to HR above 250 and SpO2 below 25, chosen only to
exercise software branches, not clinical criteria. Numeric input bounds are
format checks, not physiological validity checks.

Docker: `docker build -t caos-dev .` and
`docker run --rm -p 127.0.0.1:8000:8000 caos-dev`.
Do not expose the unauthenticated service to the internet. Container audit
files are ephemeral unless a writable volume is mounted.

See [architecture](docs/architecture.md), [safety](docs/safety.md),
and [regulatory](docs/regulatory.md).
