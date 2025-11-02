from datetime import datetime, timezone
from typing import Any, Dict

PII_FIELDS = {"email", "full_name"}

def format_freshness(updated_at: str) -> str:
    # updated_at is ISO8601 string
    try:
        ts = datetime.fromisoformat(updated_at.replace("Z", "+00:00"))
    except Exception:
        return "unknown"
    now = datetime.now(timezone.utc)
    delta = now - ts
   
    seconds = int(delta.total_seconds())
    if seconds < 60:
        return f"{seconds}s"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes}m"
    hours = minutes // 60
    if hours < 24:
        return f"{hours}h"
    days = hours // 24
    return f"{days}d"

def mask_pii(data: Dict[str, Any], mask: bool) -> Dict[str, Any]:
    if not mask:
        return data
    masked = {}
    for k, v in data.items():
        if k in PII_FIELDS and isinstance(v, str) and v:
            # simple mask: keep first char and domain for emails, otherwise star out most chars
            if k == "email" and "@" in v:
                user, domain = v.split("@", 1)
                masked_user = user[:1] + "***"
                masked[k] = masked_user + "@" + domain
            else:
                masked[k] = v[:1] + "***"
        else:
            masked[k] = v
    return masked
