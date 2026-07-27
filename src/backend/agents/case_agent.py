"""
CaseAgent — INTERNAL ONLY.

Reads mocked SQL data, joins related records, computes risk signals, and
ties recommendations to grounded policy citations.
"""

from __future__ import annotations

from datetime import date
from typing import Any

from services.grounding import retrieve
from services.role_guard import AccessScope, RoleGuard
from services.sql_mock import compute_risks, extract_case_id, fetch_case


class CaseAgent:
    name = "CaseAgent"

    def answer(self, query: str, user_type: str, scope: AccessScope) -> dict[str, Any]:
        # Defense in depth — app.py also gates this.
        RoleGuard.assert_internal(user_type)

        case_id = extract_case_id(query)
        if not case_id:
            return {
                "answer": (
                    "Please include a case number in your question "
                    "(e.g. _\"placement history for case 10042\"_). "
                    "If you don't have a case number, search FamLink first."
                ),
                "citations": [],
                "refused": False,
            }

        payload = fetch_case(case_id)
        if not payload:
            return {
                "answer": f"No case found with id **{case_id}** in the current dataset.",
                "citations": [],
                "refused": False,
            }

        risks = compute_risks(payload)
        policy_snippets = retrieve(query, user_type="internal", top_k=3)

        answer = self._render(payload, risks)
        citations = [{"source": s.path, "heading": s.heading} for s in policy_snippets]
        return {"answer": answer, "citations": citations, "refused": False}

    # ------------------------------------------------------------------
    @staticmethod
    def _age(dob_str: str) -> int:
        d = date.fromisoformat(dob_str)
        today = date.today()
        return today.year - d.year - ((today.month, today.day) < (d.month, d.day))

    def _render(self, payload: dict[str, Any], risks: list[dict[str, str]]) -> str:
        case = payload["case"]
        children = payload["children"]
        placements = payload["placements"]
        caregivers = {c["CaregiverId"]: c for c in payload["caregivers"]}

        lines: list[str] = []
        lines.append(f"### Case **{case['CaseId']}** — {case['Office']}")
        lines.append(
            f"Status: **{case['Status']}**  ·  Opened: {case['OpenedDate']}  "
            f"·  Next court review: {case.get('NextCourtReview') or '—'}  "
            f"·  ICWA applicable: {'**YES**' if case['IcwaApplicable'] else 'No'}"
        )
        lines.append("")

        # --- Child(ren) — PII tagged ---
        lines.append("#### Child(ren)")
        for child in children:
            tribal = child.get("TribalAffil")
            tribal_line = f"  ·  Tribal affiliation: **{tribal}**" if tribal else ""
            lines.append(
                f"- [PII:name] **{child['FirstName']} {child['LastName']}**, "
                f"age {self._age(child['DateOfBirth'])} "
                f"([PII:dob] DOB {child['DateOfBirth']}){tribal_line}"
            )
            if child.get("SpecialNeeds"):
                lines.append(f"  - Special needs: {child['SpecialNeeds']}")
        lines.append("")

        # --- Placement history table ---
        lines.append("#### Placement history")
        lines.append("")
        lines.append("| Start | End | Type | Caregiver | ICWA Compliant | End reason |")
        lines.append("|---|---|---|---|---|---|")
        for p in sorted(placements, key=lambda x: x["StartDate"]):
            cg = caregivers.get(p["CaregiverId"], {})
            icwa = p.get("IcwaCompliant")
            icwa_mark = "—" if icwa is None else ("✅" if icwa else "❌")
            lines.append(
                f"| {p['StartDate']} | {p.get('EndDate') or 'current'} | "
                f"{p['PlacementType']} | [PII:name] {cg.get('FullName','?')} "
                f"({cg.get('LicenseStatus','—')}) | {icwa_mark} | "
                f"{p.get('EndReason') or '—'} |"
            )
        lines.append("")

        # --- Risks ---
        lines.append("#### Risk signals")
        if not risks:
            lines.append("- _No automated risk signals detected._")
        else:
            for r in risks:
                sev = r["severity"].upper()
                lines.append(f"- **[{sev}]** {r['signal']}")
                lines.append(f"  - _Why it matters / basis:_ {r['basis']}")
        lines.append("")

        # --- Recommended next steps ---
        lines.append("#### Recommended next steps")
        lines.append("1. Review the high-severity signals above with your supervisor.")
        if case.get("IcwaApplicable"):
            lines.append("2. Confirm tribal notice (25 U.S.C. § 1912) is current; call the tribal ICW office, do not rely on certified mail alone.")
            lines.append("3. Document **active efforts** (not reasonable efforts) for this period in FamLink.")
        if case.get("NextCourtReview") and date.fromisoformat(case["NextCourtReview"]) < date.today():
            lines.append("4. Schedule the overdue court review immediately and notify the AAG.")
        lines.append("")

        lines.append("---")
        lines.append("_PII tags above (`[PII:…]`) are emitted so the UI / downstream consumers can redact or audit. Do not share this view outside authorized DCYF staff._")
        return "\n".join(lines)
