"""
Grounding service — keyword-based retrieval over markdown corpora.

POC implementation. Production should use Azure AI Search (hybrid retrieval
with semantic ranker) with per-document ACLs.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

# Project root: cw-policy-assistant/
ROOT = Path(__file__).resolve().parents[3]
POLICY_DIR = ROOT / "data" / "policies"
KNOWLEDGE_DIR = ROOT / "data" / "knowledge"

# Documents that are SAFE for public users (subset of policy + knowledge)
PUBLIC_POLICY_FILES = {
    "rcw-26.44-mandatory-reporting.md",
    "wac-110-148-foster-licensing.md",
    "icwa-federal-overview.md",
}
PUBLIC_KNOWLEDGE_FILES = {
    "foster-licensing-faq.md",
}

# Stop words excluded from query keywords
_STOP = {
    "a", "an", "the", "and", "or", "of", "to", "is", "are", "for", "in", "on",
    "do", "i", "me", "my", "we", "you", "your", "how", "what", "why", "where",
    "can", "should", "be", "with", "by", "this", "that", "it", "as", "at",
    "show", "tell", "please", "give", "about",
}


@dataclass
class Snippet:
    path: str        # repo-relative
    heading: str
    text: str
    score: float


# ---------------------------------------------------------------------------
def _allowed_files(user_type: str) -> list[Path]:
    files: list[Path] = []
    if user_type == "public":
        files += [POLICY_DIR / n for n in PUBLIC_POLICY_FILES if (POLICY_DIR / n).exists()]
        files += [KNOWLEDGE_DIR / n for n in PUBLIC_KNOWLEDGE_FILES if (KNOWLEDGE_DIR / n).exists()]
    else:  # internal — full access
        files += sorted(POLICY_DIR.glob("*.md"))
        files += sorted(KNOWLEDGE_DIR.glob("*.md"))
    return files


def _strip_internal_only(text: str) -> str:
    """Remove any '## INTERNAL ONLY' sections from a markdown doc (for public scope)."""
    pattern = re.compile(r"##\s*INTERNAL ONLY.*?(?=\n##\s|\Z)", re.DOTALL | re.IGNORECASE)
    return pattern.sub("", text)


def _chunk_by_heading(md: str) -> list[tuple[str, str]]:
    """
    Split markdown into (heading, body) chunks at level-2/3 headings.
    First chunk (before any heading) is labeled 'Introduction'.
    """
    chunks: list[tuple[str, str]] = []
    current_heading = "Introduction"
    buf: list[str] = []
    for line in md.splitlines():
        m = re.match(r"^#{2,3}\s+(.+)", line)
        if m:
            if buf:
                chunks.append((current_heading, "\n".join(buf).strip()))
            current_heading = m.group(1).strip()
            buf = []
        else:
            buf.append(line)
    if buf:
        chunks.append((current_heading, "\n".join(buf).strip()))
    return [(h, b) for h, b in chunks if b]


def _tokens(s: str) -> list[str]:
    return [t for t in re.findall(r"[a-zA-Z0-9]+", s.lower()) if t not in _STOP and len(t) > 1]


# ---------------------------------------------------------------------------
def retrieve(query: str, user_type: str, top_k: int = 4) -> list[Snippet]:
    """Return top-K grounding snippets for a query, scoped to the user's role."""
    q_tokens = set(_tokens(query))
    if not q_tokens:
        return []

    snippets: list[Snippet] = []
    for path in _allowed_files(user_type):
        text = path.read_text(encoding="utf-8")
        if user_type == "public":
            text = _strip_internal_only(text)

        for heading, body in _chunk_by_heading(text):
            body_tokens = set(_tokens(body))
            heading_tokens = set(_tokens(heading))
            overlap = len(q_tokens & body_tokens)
            head_overlap = len(q_tokens & heading_tokens) * 2  # weight heading matches
            score = overlap + head_overlap
            if score <= 0:
                continue
            rel = path.relative_to(ROOT).as_posix()
            snippets.append(Snippet(path=rel, heading=heading, text=body, score=float(score)))

    snippets.sort(key=lambda s: s.score, reverse=True)
    return snippets[:top_k]


def format_for_prompt(snippets: list[Snippet]) -> str:
    if not snippets:
        return "(no grounded sources matched)"
    blocks = []
    for s in snippets:
        blocks.append(f"[source: {s.path}#{s.heading}]\n{s.text}")
    return "\n\n---\n\n".join(blocks)
