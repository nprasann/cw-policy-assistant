"""
PolicyAgent — answers questions about RCW / WAC / federal child welfare law.

POC implementation produces a deterministic, grounded answer. Swap the
`_compose` method for an Azure OpenAI call (with the same prompt skeleton)
in production.
"""

from __future__ import annotations

from typing import Any

from services.grounding import retrieve, format_for_prompt
from services.role_guard import AccessScope


_PROMPT_TEMPLATE = """\
SYSTEM:
You are PolicyAgent for WA DCYF. Answer ONLY from the CONTEXT below.
Audience: {audience}.
Cite using the [source: path#heading] markers exactly as shown.
{audience_rule}

CONTEXT:
{context}

USER:
{query}
"""

_AUDIENCE_RULES = {
    "internal": "Provide procedural depth, statutory references, and cross-references.",
    "public":   "Use plain language (8th-grade reading level). Omit internal-only procedures. End with a brief disclaimer.",
}


class PolicyAgent:
    name = "PolicyAgent"

    def answer(self, query: str, user_type: str, scope: AccessScope) -> dict[str, Any]:
        snippets = retrieve(query, user_type=user_type, top_k=4)
        if not snippets:
            return {
                "answer": (
                    "I don't have an authoritative source to answer that. "
                    "For policy questions, please contact DCYF at 1-800-562-5624."
                ),
                "citations": [],
                "refused": False,
            }

        prompt = _PROMPT_TEMPLATE.format(
            audience=user_type,
            audience_rule=_AUDIENCE_RULES[user_type],
            context=format_for_prompt(snippets),
            query=query,
        )

        answer = self._compose(query, user_type, snippets, prompt)
        citations = [{"source": s.path, "heading": s.heading} for s in snippets]
        return {"answer": answer, "citations": citations, "refused": False}

    # -- Mock LLM ----------------------------------------------------------
    def _compose(self, query: str, user_type: str, snippets, prompt: str) -> str:
        """
        Mocked LLM. Composes a deterministic, grounded answer by stitching
        snippet leads with cite markers. Replace with an Azure OpenAI call.
        """
        bullets = []
        for s in snippets:
            first_para = s.text.strip().split("\n\n", 1)[0]
            # Trim to ~600 chars
            if len(first_para) > 600:
                first_para = first_para[:600].rsplit(" ", 1)[0] + "…"
            bullets.append(f"- **{s.heading}** — {first_para}\n  _[source: {s.path}#{s.heading}]_")

        body = "\n\n".join(bullets)

        if user_type == "public":
            footer = (
                "\n\n---\n"
                "_This is informational and not legal advice. "
                "For your specific situation, please contact DCYF at 1-800-562-5624. "
                "If a child is in immediate danger, call 911 or 1-866-END-HARM._"
            )
        else:
            footer = (
                "\n\n---\n"
                "_Internal procedure references are in the cited documents. "
                "Confirm latest revisions in FamLink before action._"
            )

        intro = f"Here is what the policy sources say about: _{query}_\n\n"
        return intro + body + footer
