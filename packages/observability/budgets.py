from __future__ import annotations

"""AI cost governance: per tenant/project/user/model with soft/hard limits + alerts."""
from packages.resilience.policy import BudgetExceeded

SPEND: dict[tuple, float] = {}
ALERTS: list[dict] = []
LEDGER: list[dict] = []
LIMITS = {"monthly_usd": 25.0, "alert_threshold": 0.8, "hard_limit_usd": 50.0}
def charge(tenant="default", project="default", user="-", model="local", task="-", cost_usd=0.0) -> dict:
    import time as _t
    key = (tenant, project, user, model)
    SPEND[key] = SPEND.get(key, 0.0) + cost_usd
    LEDGER.append({"ts": _t.time(), "tenant": tenant, "project": project, "user": user, "model": model, "task": task, "cost": cost_usd})
    total_tenant = sum(v for (t, *_), v in SPEND.items() if t == tenant)
    status = "ok"
    if total_tenant >= LIMITS["hard_limit_usd"]:
        status = "hard_exceeded"; raise BudgetExceeded(f"tenant {tenant} hard limit")
    elif total_tenant >= LIMITS["monthly_usd"] * LIMITS["alert_threshold"]:
        status = "alert"; ALERTS.append({"tenant": tenant, "spend": total_tenant})
    from packages.observability.cost import USAGE
    USAGE["cost_usd"] = round(USAGE.get("cost_usd", 0.0) + cost_usd, 6)
    return {"spend_tenant": round(total_tenant, 6), "status": status}
def report(groupby="tenant", period="total") -> dict:
    import time as _t
    now = _t.time()
    window = {"total": 0, "daily": 86400, "weekly": 7 * 86400, "monthly": 30 * 86400}[period]
    agg: dict[str, float] = {}
    if period == "total":
        for (t, p, u, m), v in SPEND.items():
            k = {"tenant": t, "project": p, "user": u, "model": m}[groupby]
            agg[k] = round(agg.get(k, 0.0) + v, 6)
        return agg
    for e in LEDGER:
        if now - e["ts"] > window:
            continue
        k = e[{"tenant": "tenant", "project": "project", "user": "user", "model": "model"}[groupby]]
        agg[k] = round(agg.get(k, 0.0) + e["cost"], 6)
    return agg
