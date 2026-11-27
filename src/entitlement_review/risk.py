from __future__ import annotations
from datetime import date
from typing import Tuple, List
from .models import Entitlement

BROAD_SCOPES = ("org:", "root")


def score(e: Entitlement, policy: dict, as_of: date) -> Tuple[int, List[str]]:
    w = policy["weights"]
    s, reasons = 0, []
    if e.privileged:
        s += w["privileged"]; reasons.append("privileged role")
    if e.scope == "*" or e.scope.startswith(BROAD_SCOPES):
        s += w["broad_scope"]; reasons.append("broad scope")
    if e.principal_type == "external":
        s += w["external"]; reasons.append("external principal")
    if e.principal_type == "service" and e.privileged:
        s += w["privileged_service"]; reasons.append("privileged service identity")
    if e.last_used is None:
        s += w["never_used"]; reasons.append("never used")
    else:
        idle = (as_of - e.last_used).days
        if idle >= policy["dormant_days"]:
            s += w["dormant"]; reasons.append(f"dormant {idle}d")
        elif idle >= policy["stale_days"]:
            s += w["stale"]; reasons.append(f"stale {idle}d")
    if not e.manager and not e.resource_owner:
        s += w["orphaned"]; reasons.append("no owner")
    return min(s, 100), reasons


def tier(s: int, policy: dict) -> str:
    t = policy["thresholds"]
    return "high" if s >= t["high"] else "medium" if s >= t["medium"] else "low"
