from __future__ import annotations
from collections import Counter
from typing import List
from .models import ReviewItem


def summary(items: List[ReviewItem]) -> dict:
    n = len(items)
    decided = [i for i in items if i.status != "OPEN"]
    by_human = [i for i in decided if i.decided_by != "system"]
    return {
        "in_scope": n,
        "decided": len(decided),
        "completion_pct": round(100 * len(decided) / n, 1) if n else 100.0,
        "human_completion_pct": round(100 * len(by_human) / n, 1) if n else 100.0,
        "revoked": sum(i.status in ("REVOKED", "AUTO_REVOKED") for i in items),
        "auto_revoked": sum(i.status == "AUTO_REVOKED" for i in items),
        "escalated": sum(i.escalated for i in items),
        "by_tier": dict(Counter(i.tier for i in items)),
        "by_cloud": dict(Counter(i.entitlement.cloud for i in items)),
        "still_open": sum(i.status == "OPEN" for i in items),
    }


def executive_markdown(items: List[ReviewItem], opened_on, as_of) -> str:
    s = summary(items)
    lines = [
        "# Cloud Entitlement Review - Executive Summary",
        f"Campaign opened {opened_on}, status as of {as_of}.", "",
        "| Metric | Value |", "|---|---|",
        f"| Entitlements in scope | {s['in_scope']} |",
        f"| Decided | {s['decided']} ({s['completion_pct']}%) |",
        f"| Decided by humans | {s['human_completion_pct']}% |",
        f"| Revoked (incl. auto) | {s['revoked']} (auto: {s['auto_revoked']}) |",
        f"| Escalated | {s['escalated']} |",
        f"| Still open | {s['still_open']} |", "",
        "## Items needing attention", "",
        "| Item | Cloud | Principal | Role | Tier | Status | Reviewer |", "|---|---|---|---|---|---|---|",
    ]
    for i in sorted(items, key=lambda x: -x.risk_score):
        if i.status in ("OPEN", "AUTO_REVOKED", "REVOKED"):
            e = i.entitlement
            lines.append(f"| {i.item_id} | {e.cloud} | {e.principal} | {e.role} | {i.tier} | {i.status} | {i.reviewer} |")
    return "\n".join(lines) + "\n"
