# Grounding Strategy

The assistant **never** answers from the LLM's parametric knowledge alone for policy or case questions. Every substantive answer is grounded in one or more of:

1. **Policy documents** — `data/policies/*.md`
2. **Knowledge documents** — `data/knowledge/*.md`
3. **SQL records** (case data) — `data/sql/sample-data.json`

## Source Map

| Source | Contents | Audience |
|---|---|---|
| `data/policies/rcw-26.44-mandatory-reporting.md` | RCW 26.44 (Abuse of Children — reporting & investigation) | public + internal |
| `data/policies/wac-110-148-foster-licensing.md` | WAC 110-148 (Foster home licensing requirements) | public + internal |
| `data/policies/icwa-federal-overview.md` | ICWA federal overview (25 U.S.C. § 1901+) | public + internal |
| `data/knowledge/placement-best-practices.md` | Tribal-knowledge best practices for placement decisions | internal |
| `data/knowledge/foster-licensing-faq.md` | Plain-language FAQ for applicants | public |
| `data/knowledge/tribal-engagement-tips.md` | Practical tips for ICWA cases | internal |
| `data/sql/sample-schema.sql` | Mock SQL Server schema | (schema only — not in answers) |
| `data/sql/sample-data.json` | Mock case records | internal only |

## Retrieval Pattern (POC)

1. Normalize query (lowercase, strip stop words).
2. For each allowed document path (scope from Role Guard):
   - Score by keyword + heading overlap.
3. Return top-K snippets (heading + paragraph).
4. Concatenate into prompt under `CONTEXT:` block, with `[source: path#heading]` markers.

> Production: replace with **Azure AI Search** (hybrid keyword + vector + semantic ranker), per-source ACLs, and per-document classification tags.

## Prompt Grounding Pattern

```
SYSTEM:
You are {AgentName}. Answer ONLY using the CONTEXT below.
If the context is insufficient, say: "I don't have an authoritative source for that."
Always cite via [source: path#heading].

CONTEXT:
---
[source: data/policies/rcw-26.44-mandatory-reporting.md#who-must-report]
Any practitioner, school employee... shall report...

[source: data/knowledge/foster-licensing-faq.md#how-long-does-it-take]
The licensing process typically takes 3–6 months...
---

USER:
{query}
```

## SQL Grounding (Internal Only)

For case queries, the orchestrator:

1. Extracts case id / child id from query (regex `case\s*(\d+)` etc.).
2. Calls `sql_mock.fetch_case(case_id)` → returns joined `cases + children + placements + visits` JSON.
3. Embeds JSON in prompt under `CONTEXT - CASE DATA:`.
4. Embeds related policy snippets under `CONTEXT - POLICY:`.

## Refusal Patterns

| Condition | Response |
|---|---|
| Public user requests case data | "I can't share case-specific information. If you are a DCYF case worker, please sign in." |
| No grounded source for query | "I don't have an authoritative source for that. Please contact DCYF at 1-800-562-5624." |
| Crisis language detected | Surface 1-866-END-HARM (child abuse) or 988 (suicide & crisis) first, then answer. |
