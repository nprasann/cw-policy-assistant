"""
Mocked SQL Server access for the POC.

Reads data/sql/sample-data.json and exposes simple lookup methods.
Production: replace with parameterized queries against Azure SQL with
row-level security; never concatenate user input into SQL.
"""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
DATA_FILE = ROOT / "data" / "sql" / "sample-data.json"


def _load() -> dict[str, Any]:
    with DATA_FILE.open(encoding="utf-8") as f:
        return json.load(f)


def extract_case_id(query: str) -> int | None:
    """Look for 'case 10042' / 'case#10042' / 'case_id 10042' patterns."""
    m = re.search(r"case[\s#_]*?(\d{3,6})", query.lower())
    return int(m.group(1)) if m else None


def fetch_case(case_id: int) -> dict[str, Any] | None:
    """Return a single case joined with children, placements, visits, caregivers."""
    db = _load()

    case = next((c for c in db["cases"] if c["CaseId"] == case_id), None)
    if not case:
        return None

    children = [c for c in db["children"] if c["CaseId"] == case_id]
    child_ids = {c["ChildId"] for c in children}

    placements = [p for p in db["placements"] if p["ChildId"] in child_ids]
    visits = [v for v in db["visits"] if v["ChildId"] in child_ids]

    caregiver_ids = {p["CaregiverId"] for p in placements}
    caregivers = [c for c in db["caregivers"] if c["CaregiverId"] in caregiver_ids]

    return {
        "case": case,
        "children": children,
        "placements": placements,
        "visits": visits,
        "caregivers": caregivers,
    }


def compute_risks(case_payload: dict[str, Any]) -> list[dict[str, str]]:
    """Heuristic risk signals — would be ML / rules engine in production."""
    risks: list[dict[str, str]] = []
    case = case_payload["case"]
    placements = case_payload["placements"]
    visits = case_payload["visits"]

    # 1. Multiple disruptions in last 6 months
    disruption_count = sum(
        1 for p in placements
        if (p.get("EndReason") or "").lower().startswith("disruption")
    )
    if disruption_count >= 1:
        risks.append({
            "signal": f"{disruption_count} placement disruption(s) in case history",
            "severity": "high" if disruption_count >= 2 else "medium",
            "basis": "Convene Child & Family Team meeting (DCYF practice model).",
        })

    # 2. ICWA compliance gap
    if case.get("IcwaApplicable"):
        non_compliant = [p for p in placements if p.get("IcwaCompliant") is False]
        if non_compliant:
            risks.append({
                "signal": f"ICWA placement non-compliant on {len(non_compliant)} episode(s) — § 1915 preferences",
                "severity": "high",
                "basis": "25 U.S.C. § 1915; document active efforts and tribal consultation.",
            })

    # 3. Court review overdue
    nxt = case.get("NextCourtReview")
    if nxt:
        if datetime.fromisoformat(nxt).date() < date.today():
            risks.append({
                "signal": f"Court review overdue (was due {nxt})",
                "severity": "high",
                "basis": "RCW 13.34.138 — periodic review hearings.",
            })

    # 4. Missed visits
    missed = [v for v in visits if v.get("Attended") is False]
    if len(missed) >= 1:
        risks.append({
            "signal": f"{len(missed)} missed parent/sibling visit(s) on record",
            "severity": "medium",
            "basis": "Reunification progress at risk; assess barriers.",
        })

    # 5. Caregiver license pending
    caregivers = case_payload["caregivers"]
    if any(c.get("LicenseStatus") == "Pending" for c in caregivers):
        risks.append({
            "signal": "Caregiver(s) with pending license status",
            "severity": "medium",
            "basis": "WAC 110-148 — verify licensing path; coordinate with licensor.",
        })

    return risks
