"""
Role Guard — POC access control.

In production this is replaced by Microsoft Entra ID role claims
plus SQL row-level security plus Azure AI Search per-document ACLs.
"""

from __future__ import annotations

from dataclasses import dataclass, field


class AccessDenied(Exception):
    """Raised when a request fails role checks."""


@dataclass
class AccessScope:
    user_type: str
    can_access_pii: bool
    allowed_sources: list[str] = field(default_factory=list)
    allowed_agents: list[str] = field(default_factory=list)


_ROLE_TABLE: dict[str, AccessScope] = {
    "internal": AccessScope(
        user_type="internal",
        can_access_pii=True,
        allowed_sources=["policies", "knowledge", "sql"],
        allowed_agents=["PolicyAgent", "CaseAgent", "PublicAssistant"],
    ),
    "public": AccessScope(
        user_type="public",
        can_access_pii=False,
        allowed_sources=["policies:public", "knowledge:public"],
        allowed_agents=["PolicyAgent", "PublicAssistant"],
    ),
}


class RoleGuard:
    """Resolves a request's effective scope."""

    def scope_for(self, user_type: str) -> AccessScope:
        scope = _ROLE_TABLE.get(user_type)
        if scope is None:
            raise AccessDenied(f"Unknown userType: {user_type!r}")
        return scope

    @staticmethod
    def assert_internal(user_type: str) -> None:
        if user_type != "internal":
            raise AccessDenied(
                "This action requires internal (case worker) access."
            )
