"""
PublicAssistant — friendly help for the public.

Surfaces public knowledge + public policy summaries. Refuses any PII
or case-specific question.
"""

from __future__ import annotations

import re
from typing import Any

from services.grounding import retrieve
from services.role_guard import AccessScope

_CRISIS_PATTERNS = [
    r"\bhurt(ing)?\b", r"\babuse\b", r"\bneglect\b", r"\bsuicid", r"\bself[- ]harm",
    r"\bin danger\b", r"\bbeing hit\b",
]

_PII_PATTERNS = [
    r"\bcase\s*\d{3,}\b",
    r"\bssn\b", r"\b\d{3}-\d{2}-\d{4}\b",
    r"\bdob\b", r"\b\d{2}/\d{2}/\d{4}\b",
]


def _crisis_banner() -> str:
    return (
        "> **If a child is in immediate danger, call 911.**\n"
        "> **Statewide child abuse / neglect hotline (24/7): 1-866-END-HARM (1-866-363-4276).**\n"
        "> **Suicide & crisis lifeline: 988.**\n"
    )


class PublicAssistant:
    name = "PublicAssistant"

    def answer(self, query: str, user_type: str, scope: AccessScope) -> dict[str, Any]:
        q_lower = query.lower()

        # 1. PII attempt → refuse
        if any(re.search(p, q_lower) for p in _PII_PATTERNS):
            return {
                "answer": (
                    "I can't look up case-specific information. "
                    "If you are a DCYF case worker, please sign in with state credentials. "
                    "If you're a family member or community member with concerns about a child, call **1-866-END-HARM**."
                ),
                "citations": [],
                "refused": True,
            }

        # 2. Retrieve public-only grounding
        snippets = retrieve(query, user_type="public", top_k=4)

        # 3. Crisis pre-pend
        prelude = _crisis_banner() + "\n" if any(re.search(p, q_lower) for p in _CRISIS_PATTERNS) else ""

        if not snippets:
            return {
                "answer": (
                    prelude
                    + "I don't have a specific answer for that yet. "
                    + "You can reach DCYF directly at **1-800-562-5624**, or visit https://www.dcyf.wa.gov."
                ),
                "citations": [],
                "refused": False,
            }

        # 4. Build a plain-language, structured answer
        body_parts: list[str] = []
        for s in snippets:
            first = s.text.strip().split("\n\n", 1)[0]
            if len(first) > 500:
                first = first[:500].rsplit(" ", 1)[0] + "…"
            body_parts.append(f"**{s.heading}**\n{first}\n_[from {s.path}]_")

        body = "\n\n".join(body_parts)
        footer = (
            "\n\n---\n"
            "I'm an AI assistant. For your specific situation, please contact "
            "**DCYF at 1-800-562-5624** or visit https://www.dcyf.wa.gov."
        )

        return {
            "answer": prelude + body + footer,
            "citations": [{"source": s.path, "heading": s.heading} for s in snippets],
            "refused": False,
        }
