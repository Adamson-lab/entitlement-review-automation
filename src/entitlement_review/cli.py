from __future__ import annotations
import argparse, json, os
from datetime import date
from .collectors import FileCollector
from .campaign import open_campaign, apply_decisions, enforce_sla, execute_revocations
from .evidence import EvidenceLog
from .remediation import DryRunRemediator
from .report import summary, executive_markdown


def run(args) -> int:
    policy = json.load(open(args.policy))
    as_of = date.fromisoformat(args.as_of) if args.as_of else date.today()
    opened = date.fromisoformat(args.opened_on) if args.opened_on else as_of
    log = EvidenceLog()
    items = open_campaign(FileCollector(args.entitlements).collect(), policy, opened, log)
    if args.decisions:
        apply_decisions(items, json.load(open(args.decisions)), log)
    enforce_sla(items, policy, opened, as_of, log)
    execute_revocations(items, DryRunRemediator(), log, as_of)
    os.makedirs(args.out, exist_ok=True)
    json.dump([i.to_dict() for i in items], open(f"{args.out}/campaign.json", "w"), indent=2)
    open(f"{args.out}/executive_summary.md", "w").write(executive_markdown(items, opened, as_of))
    log.write(f"{args.out}/evidence.jsonl")
    print(json.dumps(summary(items), indent=2))
    print("evidence chain valid:", EvidenceLog.verify(f"{args.out}/evidence.jsonl"))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="entitlement-review")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="open a campaign, apply decisions, enforce SLAs, emit evidence")
    r.add_argument("--entitlements", required=True)
    r.add_argument("--policy", default="policy.json")
    r.add_argument("--decisions")
    r.add_argument("--opened-on")
    r.add_argument("--as-of")
    r.add_argument("--out", default="out")
    r.set_defaults(fn=run)
    a = p.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    raise SystemExit(main())
