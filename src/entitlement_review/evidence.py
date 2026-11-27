"""Tamper-evident audit trail: each event embeds the hash of the previous one."""
from __future__ import annotations
import hashlib, json
from datetime import date


class EvidenceLog:
    def __init__(self):
        self.events = []

    def append(self, etype: str, item_id: str, detail: dict, on: date) -> None:
        prev = self.events[-1]["hash"] if self.events else "GENESIS"
        body = {"seq": len(self.events) + 1, "date": on.isoformat(), "type": etype,
                "item_id": item_id, "detail": detail, "prev_hash": prev}
        body["hash"] = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        self.events.append(body)

    def write(self, path: str) -> None:
        with open(path, "w") as f:
            for e in self.events:
                f.write(json.dumps(e, sort_keys=True) + "\n")

    @staticmethod
    def verify(path: str) -> bool:
        prev = "GENESIS"
        with open(path) as f:
            for line in f:
                e = json.loads(line)
                h = e.pop("hash")
                if e["prev_hash"] != prev:
                    return False
                if hashlib.sha256(json.dumps(e, sort_keys=True).encode()).hexdigest() != h:
                    return False
                prev = h
        return True
