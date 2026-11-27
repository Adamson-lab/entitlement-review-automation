from __future__ import annotations
from .models import Entitlement


class DryRunRemediator:
    """Default. Records what would happen; changes nothing."""
    def revoke(self, e: Entitlement) -> str:
        return f"DRY-RUN would revoke {e.role} from {e.principal} on {e.cloud}:{e.scope}"


class TicketRemediator:  # pragma: no cover
    """Pattern for regulated shops: open a change ticket instead of mutating IAM directly.
    Implement .revoke() against your ITSM API and let the pipeline apply the change."""
    def revoke(self, e: Entitlement) -> str:
        raise NotImplementedError
