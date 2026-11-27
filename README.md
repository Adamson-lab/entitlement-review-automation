# Periodic Cloud Entitlement Review Automation

> Automated, risk-tiered, evidence-grade access recertification across AWS, Azure and GCP: who has what, who must certify it, what gets revoked when nobody answers, and a tamper-evident audit trail to prove it.

**Audience:** CISOs, heads of internal audit, cloud platform leads, and regulated-sector control owners (banks, public sector, critical infrastructure) who need periodic access reviews that actually finish on time.

## The problem

Manual quarterly access reviews fail in predictable ways: spreadsheets nobody trusts, reviewers rubber-stamping hundreds of rows, orphaned privileged access that no one owns, and weak evidence when the auditor arrives. This repo turns the review into a pipeline with enforced SLAs and provable outcomes.

## How it works

```mermaid
flowchart LR
    A[AWS / Azure / GCP IAM] --> B[Collectors<br/>normalise to Entitlement]
    B --> C[Risk scoring<br/>privilege, scope, idle time, ownership]
    C --> D{Due for review?<br/>cadence by risk tier}
    D -- no --> Z[Skip until next cycle]
    D -- yes --> E[Open campaign<br/>assign reviewer, set SLA]
    E --> F[Reviewer decision<br/>certify / revoke / modify]
    E --> G[SLA engine<br/>escalate, auto-revoke high risk]
    F --> H[Remediation<br/>dry-run or ticket]
    G --> H
    F --> I[(Hash-chained<br/>evidence log)]
    G --> I
    H --> I
    I --> J[Executive summary<br/>+ audit evidence]
```

## Review lifecycle

```mermaid
stateDiagram-v2
    [*] --> OPEN: item opened
    OPEN --> CERTIFIED: reviewer certifies
    OPEN --> MODIFIED: reviewer scopes down
    OPEN --> REVOKED: reviewer revokes
    OPEN --> ESCALATED: day 7 no decision
    ESCALATED --> CERTIFIED
    ESCALATED --> REVOKED
    ESCALATED --> AUTO_REVOKED: day 21, high risk only
    REVOKED --> [*]
    AUTO_REVOKED --> [*]
    CERTIFIED --> [*]
    MODIFIED --> [*]
```

## Control design

| Control | Behaviour |
|---|---|
| Risk-tiered cadence | High risk every 90 days, medium 180, low 365 (`policy.json`) |
| Separation of duties | A principal can never review their own access; falls back to resource owner, then security |
| Reviewer validation | Decisions from anyone but the assigned reviewer are rejected and logged |
| Escalation | Unanswered items escalate to a named contact after 7 days |
| Fail-safe default | Unanswered high-risk items auto-revoke after 21 days; low and medium stay open |
| Recommendations | Dormant, never-used and ownerless access is pre-marked REVOKE to cut reviewer fatigue |
| Evidence | Every event is SHA-256 hash-chained; `verify` detects any edit to history |
| Safe remediation | Default remediator is dry-run; production pattern is ticket-driven change |

## Risk model

Score is a capped sum of weighted signals (all tunable in `policy.json`): privileged role, broad scope (org or root), external principal, privileged service identity, never used, dormant or stale, and no owner. Tiers: high >= 60, medium >= 30.

## Quick start

Python 3.10+, standard library only.

```bash
make test
make demo
```

The demo opens a campaign on 2026-11-01 over sample multi-cloud data, applies reviewer decisions, enforces SLAs as of 2026-11-27, then writes to `out/`:

- `campaign.json` - every review item with score, reasons, reviewer, status
- `executive_summary.md` - completion, revocations, escalations, items needing attention
- `evidence.jsonl` - hash-chained audit trail

Sample outcome: the orphaned GCP root owner and the external Azure Owner are auto-revoked, a reviewer's revoke is executed, and a self-approval attempt is rejected and logged.

## Layout

```
src/entitlement_review/
  collectors.py   per-cloud adapters (file collector works offline)
  risk.py         scoring and tiering
  campaign.py     scheduling, reviewer routing, decisions, SLA enforcement
  remediation.py  dry-run and ticket-based revocation
  evidence.py     hash-chained audit log
  report.py       executive summary
  cli.py          entry point
policy.json       thresholds, cadences, SLAs, contacts
data/             sample entitlements and decisions
tests/            unit tests
```

## Going to production

The AWS, Azure and GCP collectors are documented stubs listing the exact APIs to wrap (IAM Identity Center, Graph and RBAC with PIM, Cloud Asset Inventory with IAM Recommender). Wire them to your credentials and IdP, replace the decision file with your review UI or ticketing system, and use the ticket remediator so revocations pass through change control. Sample identities use `example.com` and are fictional.

## Roadmap

- Live collectors for the three clouds
- Decision intake from ServiceNow / Jira / Slack approvals
- Just-in-time access conversion as a fourth decision outcome
- Attestation sign-off export for SOX, DORA and ISO 27001 evidence packs
