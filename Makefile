demo:
	PYTHONPATH=src python -m entitlement_review run --entitlements data/sample_entitlements.json \
	  --decisions data/sample_decisions.json --opened-on 2026-11-01 --as-of 2026-11-27 --out out
test:
	PYTHONPATH=src python -m unittest discover -s tests -v
