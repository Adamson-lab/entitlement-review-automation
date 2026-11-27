from __future__ import annotations
from datetime import date, timedelta
from typing import List
from .models import Entitlement, ReviewItem
from .risk import score, tier
from .evidence import EvidenceLog


def is_due(e: Entitlement, t: str, policy: dict, as_of: date) -> bool:
    cadence = policy["cadence_days"][t]
    base = e.last_reviewed or e.granted_on
    return (as_of - base).days >= cadence


def pick_reviewer(e: Entitlement, policy: dict) -> str:
    # Never let a principal certify their own access.
    for cand in (e.manager, e.resource_owner):
        if cand and cand != e.principal:
            return cand
    return policy["fallback_reviewer"]


def recommend(reasons: List[str]) -> str:
    stale = ("dormant", "never used", "no owner")
    return "REVOKE" if any(r.startswith(stale) for r in reasons) else "CERTIFY"


def open_campaign(ents: List[Entitlement], policy: dict, opened_on: date,
                  log: EvidenceLog) -> List[ReviewItem]:
    items = []
    for e in ents:
        s, reasons = score(e, policy, opened_on)
        t = tier(s, policy)
        if not is_due(e, t, policy, opened_on):
            continue
        it = ReviewItem(
            item_id=f"REV-{opened_on:%Y%m%d}-{e.id}", entitlement=e, risk_score=s,
            tier=t, reasons=reasons, reviewer=pick_reviewer(e, policy),
            due_on=opened_on + timedelta(days=policy["sla_days"]),
            recommendation=recommend(reasons))
        items.append(it)
        log.append("ITEM_OPENED", it.item_id, {"tier": t, "score": s, "reviewer": it.reviewer,
                                               "recommendation": it.recommendation}, opened_on)
    return items


def apply_decisions(items: List[ReviewItem], decisions: List[dict], log: EvidenceLog) -> None:
    by_id = {i.item_id: i for i in items}
    for d in decisions:
        it = by_id.get(d["item_id"])
        if not it or it.status != "OPEN":
            continue
        on = date.fromisoformat(d["on"])
        if d["by"] != it.reviewer:
            log.append("DECISION_REJECTED", it.item_id,
                       {"by": d["by"], "reason": "not the assigned reviewer"}, on)
            continue
        it.status = {"certify": "CERTIFIED", "revoke": "REVOKED", "modify": "MODIFIED"}[d["decision"]]
        it.decided_by, it.decided_on = d["by"], on
        log.append("DECISION", it.item_id, {"decision": d["decision"], "by": d["by"],
                                            "comment": d.get("comment", "")}, on)


def enforce_sla(items: List[ReviewItem], policy: dict, opened_on: date, as_of: date,
                log: EvidenceLog) -> None:
    age = (as_of - opened_on).days
    for it in items:
        if it.status != "OPEN":
            continue
        if age >= policy["escalate_after_days"] and not it.escalated:
            it.escalated = True
            log.append("ESCALATED", it.item_id, {"to": policy["escalation_contact"]}, as_of)
        if it.tier == "high" and age >= policy["auto_revoke_high_after_days"]:
            it.status, it.decided_by, it.decided_on = "AUTO_REVOKED", "system", as_of
            log.append("AUTO_REVOKED", it.item_id, {"reason": "no decision on high-risk item"}, as_of)


def execute_revocations(items: List[ReviewItem], remediator, log: EvidenceLog, as_of: date) -> None:
    for it in items:
        if it.status in ("REVOKED", "AUTO_REVOKED"):
            log.append("REMEDIATION", it.item_id, {"result": remediator.revoke(it.entitlement)}, as_of)
