# Design notes

- **Fail-safe vs availability:** auto-revoke applies to high-risk items only. Revoking a dormant org-wide owner is low blast radius; revoking medium-risk access on a timer risks outages. Tune `auto_revoke_high_after_days` to your risk appetite.
- **Evidence integrity:** the hash chain is tamper-evident, not tamper-proof. For stronger guarantees, ship `evidence.jsonl` to write-once storage (S3 Object Lock, Azure immutable blob, GCS retention lock) and anchor the final hash externally.
- **Reviewer quality:** recommendations and risk tiers are there to focus attention. Track human completion rate separately from total completion; auto-revokes should not mask reviewer non-engagement.
