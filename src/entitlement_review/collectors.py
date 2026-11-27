"""Collectors normalise per-cloud IAM data into Entitlement records.

FileCollector works offline (used for demo and tests). The cloud collectors
document the API calls each adapter must wrap; they are intentionally thin so
you can wire them to your own credentials, org structure and IdP.
"""
from __future__ import annotations
import json
from abc import ABC, abstractmethod
from typing import List
from .models import Entitlement


class Collector(ABC):
    @abstractmethod
    def collect(self) -> List[Entitlement]: ...


class FileCollector(Collector):
    def __init__(self, path: str):
        self.path = path

    def collect(self) -> List[Entitlement]:
        with open(self.path) as f:
            return [Entitlement.from_dict(d) for d in json.load(f)]


class AWSCollector(Collector):  # pragma: no cover - needs credentials
    """Wrap: organizations.list_accounts, IAM Identity Center
    list_account_assignments, iam.get_account_authorization_details, and
    iam.generate_service_last_accessed_details for last_used."""
    def collect(self):
        raise NotImplementedError("Wire the boto3 calls listed in the docstring.")


class AzureCollector(Collector):  # pragma: no cover
    """Wrap: Microsoft Graph roleManagement/directory/roleAssignments,
    Azure RBAC role assignments per subscription, PIM eligible schedules,
    and Entra sign-in logs for last_used."""
    def collect(self):
        raise NotImplementedError


class GCPCollector(Collector):  # pragma: no cover
    """Wrap: Cloud Asset Inventory searchAllIamPolicies and IAM Recommender
    unused-role insights for last_used."""
    def collect(self):
        raise NotImplementedError
