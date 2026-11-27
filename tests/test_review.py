import json, os, sys, tempfile, unittest
from datetime import date
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from entitlement_review.collectors import FileCollector
from entitlement_review.campaign import open_campaign, apply_decisions, enforce_sla, pick_reviewer
from entitlement_review.evidence import EvidenceLog
from entitlement_review.risk import score, tier

POLICY = json.load(open(os.path.join(ROOT, "policy.json")))
ENTS = FileCollector(os.path.join(ROOT, "data/sample_entitlements.json")).collect()
OPENED = date(2026, 11, 1)


def campaign():
    log = EvidenceLog()
    return open_campaign(ENTS, POLICY, OPENED, log), log


class Tests(unittest.TestCase):
    def test_orphaned_never_used_root_is_high(self):
        e = next(x for x in ENTS if x.id == "E005")
        s, _ = score(e, POLICY, OPENED)
        self.assertEqual(tier(s, POLICY), "high")

    def test_no_self_review(self):
        e = next(x for x in ENTS if x.id == "E006")
        self.assertNotEqual(pick_reviewer(e, POLICY), e.principal)

    def test_self_approval_rejected(self):
        items, log = campaign()
        apply_decisions(items, json.load(open(os.path.join(ROOT, "data/sample_decisions.json"))), log)
        e6 = [i for i in items if i.entitlement.id == "E006"]
        self.assertTrue(all(i.status == "OPEN" for i in e6))

    def test_high_risk_auto_revoke_after_sla(self):
        items, log = campaign()
        enforce_sla(items, POLICY, OPENED, date(2026, 11, 27), log)
        e5 = next(i for i in items if i.entitlement.id == "E005")
        self.assertEqual(e5.status, "AUTO_REVOKED")

    def test_evidence_chain_detects_tampering(self):
        items, log = campaign()
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".jsonl") as f:
            path = f.name
        log.write(path)
        self.assertTrue(EvidenceLog.verify(path))
        txt = open(path).read().replace("high", "low", 1)
        open(path, "w").write(txt)
        self.assertFalse(EvidenceLog.verify(path))


if __name__ == "__main__":
    unittest.main()
