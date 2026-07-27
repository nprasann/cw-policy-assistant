# Security & Access Control

## Threat Model (POC)

| Threat | Mitigation (POC) | Mitigation (Production) |
|---|---|---|
| Public user accessing PII | Role Guard rejects scope; CaseAgent refuses | Entra ID role claims; RLS in SQL; Azure AI Search ACLs |
| PII echoed in LLM response | Regex/keyword PII redactor | Azure AI Language PII detection + DLP |
| Prompt injection from grounding docs | Sandboxed CONTEXT block, instructions outside CONTEXT | Content classifiers, prompt shield, signed documents |
| Out-of-policy advice / hallucination | Grounded-only answer pattern, refusal on no-source | Azure OpenAI content filter + grounded generation eval |
| Logging of sensitive data | Stdout only (POC) | App Insights with PII scrubbing, SIEM forwarding |
| Cross-case data leakage | Single-case fetch per request | Parameterized SQL + RLS + audit logs |

## Role-Based Access Control (RBAC)

Two roles in the POC:

```python
ROLES = {
  "internal": {
    "can_access_pii": True,
    "allowed_sources": ["policies", "knowledge", "sql"],
    "allowed_agents":  ["PolicyAgent", "CaseAgent", "PublicAssistant"],
  },
  "public": {
    "can_access_pii": False,
    "allowed_sources": ["policies:public", "knowledge:public"],
    "allowed_agents":  ["PolicyAgent", "PublicAssistant"],
  },
}
```

Enforced in [src/backend/services/role_guard.py](../src/backend/services/role_guard.py).

## PII Definition (DCYF context)

- Child or parent **name**, **DOB**, **SSN**
- **Address**, phone, email
- **Case number** (when tied to a person)
- **Tribal affiliation** (sensitive per ICWA — internal only)
- **School name** (can reidentify)
- **Court docket number**

## Logging & Audit

- Every `/chat` request logs: `timestamp, userType, agent, query_hash, case_id (if any), refusal? (bool)`.
- Production: forward to Microsoft Sentinel; retain per WA State records retention schedule.

## Compliance Targets (Production)

- **WaTech OCIO 141.10** (State of Washington IT Security)
- **CJIS** (if integrated with court / law enforcement data)
- **HIPAA** (behavioral health data)
- **Title IV-E** record-keeping
- **ICWA** notice & record requirements
- **FERPA** (education records)
- **State of Washington data classification: Category 4 (Confidential — sensitive)**

## "Public" Mode Safety Net

In addition to Role Guard, every public response passes through:

1. PII regex/keyword scrubber.
2. Banned-topic check (no internal-only procedure descriptions).
3. Crisis keyword check → resource cards prepended.
