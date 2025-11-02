from .db import connect, now_iso

DDL = [
    # Offline modeled profile table (warehouse analog)
    """
    CREATE TABLE IF NOT EXISTS profiles (
        user_id TEXT PRIMARY KEY,
        account_id TEXT,
        plan_tier TEXT,
        region TEXT,
        full_name TEXT,
        email TEXT,
        billing_status TEXT,
        last_active_at TEXT,   -- ISO time
        updated_at TEXT        -- ISO time
    )
    """,

    # Online "hot" profile (feature store analog)
    """
    CREATE TABLE IF NOT EXISTS hot_profile (
        user_id TEXT PRIMARY KEY,
        usage_7d INTEGER,
        churn_risk_score REAL,
        updated_at TEXT       -- ISO time
    )
    """,

    # Attribute registry (governance)
    """
    CREATE TABLE IF NOT EXISTS attribute_registry (
        name TEXT PRIMARY KEY,
        owner TEXT,
        definition TEXT,
        sensitivity TEXT,  -- PII or NON_PII
        sla TEXT,
        created_at TEXT
    )
    """
]

SAMPLE_PROFILES = [
    {
        "user_id": "u_001", "account_id": "a_01", "plan_tier": "Team", "region": "US",
        "full_name": "Ava Patel", "email": "ava.patel@example.com", "billing_status": "active",
        "last_active_at": "2025-10-30T14:32:10Z"
    },
    {
        "user_id": "u_002", "account_id": "a_02", "plan_tier": "Free", "region": "EU",
        "full_name": "Leo Martinez", "email": "leo.m@example.org", "billing_status": "past_due",
        "last_active_at": "2025-10-31T02:05:50Z"
    }
]

SAMPLE_HOT = [
    {"user_id": "u_001", "usage_7d": 42, "churn_risk_score": 0.12},
    {"user_id": "u_002", "usage_7d": 5, "churn_risk_score": 0.78}
]

SAMPLE_ATTRS = [
    {"name": "plan_tier", "owner": "product", "definition": "Current subscription tier", "sensitivity": "NON_PII", "sla": "24h"},
    {"name": "email", "owner": "support", "definition": "Primary email address", "sensitivity": "PII", "sla": "24h"},
    {"name": "usage_7d", "owner": "analytics", "definition": "Events in the last 7 days", "sensitivity": "NON_PII", "sla": "15m"},
    {"name": "churn_risk_score", "owner": "ml", "definition": "Model score 0..1", "sensitivity": "NON_PII", "sla": "60m"},
]

def init_db():
    conn = connect()
    cur = conn.cursor()
    for ddl in DDL:
        cur.execute(ddl)

    # Seed profiles
    for row in SAMPLE_PROFILES:
        cur.execute(
            """INSERT OR REPLACE INTO profiles
            (user_id, account_id, plan_tier, region, full_name, email, billing_status, last_active_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                row["user_id"], row["account_id"], row["plan_tier"], row["region"],
                row["full_name"], row["email"], row["billing_status"],
                row["last_active_at"], now_iso()
            )
        )

    # Seed hot
    for row in SAMPLE_HOT:
        cur.execute(
            """INSERT OR REPLACE INTO hot_profile
            (user_id, usage_7d, churn_risk_score, updated_at)
            VALUES (?, ?, ?, ?)""", (row["user_id"], row["usage_7d"], row["churn_risk_score"], now_iso())
        )

    # Seed registry
    for row in SAMPLE_ATTRS:
        cur.execute(
            """INSERT OR REPLACE INTO attribute_registry
            (name, owner, definition, sensitivity, sla, created_at)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (row["name"], row["owner"], row["definition"], row["sensitivity"], row["sla"], now_iso())
        )

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
