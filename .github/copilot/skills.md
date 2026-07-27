# Skills Catalog

Reusable capabilities available to agents in the CW Policy Assistant.

| Skill | Description | Used By |
|---|---|---|
| `policy_interpretation` | Parse and summarize RCW, WAC, federal statutes. Output cited, layered for audience. | PolicyAgent, CaseAgent, PublicAssistant |
| `case_data_analysis` | Aggregate placements, visits, court dates; compute risk signals (disruption count, ICWA flag, overdue actions). | CaseAgent |
| `sql_summarization` | Translate JSON/SQL result sets into structured natural-language tables. | CaseAgent |
| `knowledge_grounding` | Keyword + heading retrieval over `data/policies/` and `data/knowledge/`. | All agents |
| `application_assistance` | Walk users through forms (e.g., foster license), produce checklists, generate prefilled values. | PublicAssistant, CaseAgent |
| `compliance_explanation` | Explain whether an action is compliant with a given statute / WAC chapter. | PolicyAgent, CaseAgent |
| `pii_redaction` | Detect and tag/strip PII tokens (`[PII:name]`, `[PII:ssn]`, `[PII:dob]`, `[PII:address]`). | Role Guard middleware |

---

## Skill Contracts

### `policy_interpretation`
```
input  : { query: str, userType: "internal"|"public", sources: list[doc] }
output : { answer: str, citations: list[{ source, section }], next_steps: list[str] }
```

### `case_data_analysis`
```
input  : { case_id: int, sql_records: dict }
output : { summary: str, placement_history: list, risks: list[{ signal, severity, basis }] }
```

### `sql_summarization`
```
input  : { table: str, rows: list[dict] }
output : markdown_table: str
```

### `knowledge_grounding`
```
input  : { query: str, allowed_paths: list[str] }
output : { snippets: list[{ path, heading, text, score }] }
```

### `application_assistance`
```
input  : { application_type: "foster_license"|..., user_profile?: dict }
output : { checklist: list[str], forms: list[{ name, url }], estimated_time: str }
```

### `compliance_explanation`
```
input  : { scenario: str, statute_refs?: list[str] }
output : { verdict: "compliant"|"non_compliant"|"insufficient_info", rationale: str, citations: list }
```

### `pii_redaction`
```
input  : { text: str, mode: "tag"|"strip" }
output : { text: str, found: list[{ type, span }] }
```
