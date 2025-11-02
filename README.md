# User Profile Service — Minimal Demo (FastAPI + SQLite)

This is a tiny demo that implements the **centralized user profile API** we discussed:
- **Offline store (SQLite)** with a modeled `profiles` table and an `attribute_registry`.
- **Online "hot" store** simulated by a `hot_profile` table (low-latency attributes + freshness).
- **Profile API** (`/v1/profile/{user_id}`) returns attributes with **freshness metadata** and simple **RBAC/PII masking** via query params.
- Minimal admin endpoint to add attributes to the registry.

> The design mirrors a lightweight v1: one source of truth (warehouse/SQLite), an optional hot layer, and an API with access controls + freshness.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open: http://127.0.0.1:8000/docs

### Example requests

- Fetch a profile (default: PII masked):
```
GET /v1/profile/u_001
```

- Fetch a profile with PII unmasked (e.g., for support role):
```
GET /v1/profile/u_001?role=support
```

- Register a new attribute in the registry (admin simulation):
```
POST /v1/attributes
{
  "name": "usage_7d",
  "owner": "analytics",
  "definition": "Events in the last 7 days",
  "sensitivity": "NON_PII",
  "sla": "15m"
}
```

## Files

- `app/main.py` — FastAPI app, endpoints, simple RBAC/PII masking, freshness labels
- `app/db.py` — SQLite connection and helpers
- `app/bootstrap.py` — creates tables and seeds sample data
- `app/models.py` — Pydantic models
- `app/utils.py` — helper functions (freshness formatting, masking)
- `requirements.txt` — minimal deps




