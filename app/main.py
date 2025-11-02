from fastapi import FastAPI, HTTPException, Query
from typing import Dict, Any
from .db import connect, now_iso
from .models import ProfileResponse, AttributeIn, AttributeOut
from .utils import format_freshness, mask_pii

app = FastAPI(title="User Profile Service (Demo)")

# Initialize DB on import (idempotent)
from .bootstrap import init_db
init_db()

def fetch_offline_profile(conn, user_id: str) -> Dict[str, Any]:
    cur = conn.execute("SELECT * FROM profiles WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    return dict(row) if row else None

def fetch_hot_profile(conn, user_id: str) -> Dict[str, Any]:
    cur = conn.execute("SELECT * FROM hot_profile WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    return dict(row) if row else None

@app.get("/v1/profile/{user_id}", response_model=ProfileResponse)
def get_profile(user_id: str, role: str = Query("product", description="Role hint for PII masking (product/marketing/support)")):
    conn = connect()
    offline = fetch_offline_profile(conn, user_id)
    if not offline:
        conn.close()
        raise HTTPException(status_code=404, detail="User not found")

    hot = fetch_hot_profile(conn, user_id)

    # Combine attributes
    attrs: Dict[str, Any] = {
        "user_id": offline["user_id"],
        "account_id": offline["account_id"],
        "plan_tier": offline["plan_tier"],
        "region": offline["region"],
        "full_name": offline["full_name"],
        "email": offline["email"],
        "billing_status": offline["billing_status"],
        "last_active_at": offline["last_active_at"],
    }

    if hot:
        attrs.update({
            "usage_7d": hot["usage_7d"],
            "churn_risk_score": hot["churn_risk_score"],
        })

    # Freshness map
    freshness = {
        "plan_tier": format_freshness(offline["updated_at"]),
        "region": format_freshness(offline["updated_at"]),
        "full_name": format_freshness(offline["updated_at"]),
        "email": format_freshness(offline["updated_at"]),
        "billing_status": format_freshness(offline["updated_at"]),
        "last_active_at": format_freshness(offline["last_active_at"] or offline["updated_at"]),
    }
    if hot:
        freshness.update({
            "usage_7d": format_freshness(hot["updated_at"]),
            "churn_risk_score": format_freshness(hot["updated_at"]),
        })

    # Simple role-based masking
    pii_masked = role not in ("support", "admin")
    attrs = mask_pii(attrs, mask=pii_masked)

    conn.close()
    return ProfileResponse(
        user_id=user_id,
        attributes=attrs,
        freshness=freshness,
        pii_masked=pii_masked,
        attribution={"source": "warehouse.profiles_v1 + hot_profile", "as_of": now_iso()},
    )

@app.post("/v1/attributes", response_model=AttributeOut)
def register_attribute(attr: AttributeIn):
    conn = connect()
    # upsert into registry
    conn.execute(
        "INSERT OR REPLACE INTO attribute_registry (name, owner, definition, sensitivity, sla, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (attr.name, attr.owner, attr.definition, attr.sensitivity, attr.sla, now_iso())
    )
    conn.commit()
    conn.close()
    return AttributeOut(**attr.model_dump())
