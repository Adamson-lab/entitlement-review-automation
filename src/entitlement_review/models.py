from __future__ import annotations
from dataclasses import dataclass, asdict
from datetime import date
from typing import Optional


def _d(v: Optional[str]) -> Optional[date]:
    return date.fromisoformat(v) if v else None


@dataclass(frozen=True)
class Entitlement:
    id: str
    cloud: str              # aws | azure | gcp
    principal: str
    principal_type: str     # user | group | service | external
    role: str
    scope: str              # account / subscription / project / resource path
    privileged: bool
    granted_on: date
    last_used: Optional[date]
    last_reviewed: Optional[date]
    manager: Optional[str]
    resource_owner: Optional[str]

    @staticmethod
    def from_dict(d: dict) -> "Entitlement":
        return Entitlement(
            id=d["id"], cloud=d["cloud"], principal=d["principal"],
            principal_type=d["principal_type"], role=d["role"], scope=d["scope"],
            privileged=bool(d.get("privileged", False)),
            granted_on=_d(d["granted_on"]), last_used=_d(d.get("last_used")),
            last_reviewed=_d(d.get("last_reviewed")),
            manager=d.get("manager"), resource_owner=d.get("resource_owner"),
        )


@dataclass
class ReviewItem:
    item_id: str
    entitlement: Entitlement
    risk_score: int
    tier: str               # high | medium | low
    reasons: list
    reviewer: str
    due_on: date
    recommendation: str     # REVOKE | CERTIFY
    status: str = "OPEN"    # OPEN | CERTIFIED | REVOKED | AUTO_REVOKED | MODIFIED
    decided_by: Optional[str] = None
    decided_on: Optional[date] = None
    escalated: bool = False

    def to_dict(self) -> dict:
        d = asdict(self)
        for k in ("due_on", "decided_on"):
            d[k] = d[k].isoformat() if d[k] else None
        e = d["entitlement"]
        for k in ("granted_on", "last_used", "last_reviewed"):
            e[k] = e[k].isoformat() if e[k] else None
        return d
