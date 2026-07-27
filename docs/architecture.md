# Architecture

## High-Level

```
┌─────────────────────────────────────────────────────────────────────┐
│                            FRONTEND                                 │
│   Vanilla HTML/JS chat — Role selector (Internal | Public)          │
└────────────────────────────────┬────────────────────────────────────┘
                                 │ HTTPS  POST /chat
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        BACKEND (FastAPI)                            │
│                                                                     │
│   1. Role Guard   ──→ validates userType, attaches access scope     │
│   2. Intent Router ──→ classifies query → agent                     │
│   3. Agent Dispatcher                                               │
│         ├── PolicyAgent        (public + internal)                  │
│         ├── CaseAgent          (internal only)                      │
│         └── PublicAssistant    (public)                             │
│   4. Grounding Service ──→ retrieves snippets + SQL                 │
│   5. PII Redactor (post-process for public responses)               │
│                                                                     │
└────────────┬──────────────────┬──────────────────┬──────────────────┘
             ▼                  ▼                  ▼
   ┌───────────────────┐ ┌──────────────┐ ┌─────────────────────┐
   │ data/policies/*.md│ │data/knowledge│ │ data/sql/*          │
   │ (RCW/WAC/Federal) │ │ (FAQs, tips) │ │ (mocked SQL Server) │
   └───────────────────┘ └──────────────┘ └─────────────────────┘
```

## Request Lifecycle

1. Frontend POSTs `{ userType, query }` to `/chat`.
2. **Role Guard** rejects PII-bearing queries for `public`; tags request scope.
3. **Intent Router** classifies query (policy / case / public).
4. **Agent** assembles prompt with role-appropriate grounding.
5. **LLM** (mocked in POC) produces an answer.
6. **PII Redactor** post-processes if `userType=public`.
7. JSON response returned with `answer`, `citations`, `agent`, `accessScope`.

## Agents

| Agent | Triggers | Grounding | Allowed Audience |
|---|---|---|---|
| PolicyAgent | "policy", "law", "RCW", "WAC", "ICWA", "compliance" | `data/policies/` | public + internal |
| CaseAgent | "case", "child", "placement", "visit", "court", numeric case id | `data/sql/`, `data/policies/`, `data/knowledge/` | internal only |
| PublicAssistant | "how do I", "apply", "license", "foster", "FAQ" | `data/knowledge/`, public sections of `data/policies/` | public only |

## Production Path (post-hackathon)

| Concern | POC | Production |
|---|---|---|
| Auth | Role flag in request | Microsoft Entra ID + SSO, role claims |
| LLM | Mocked deterministic | Azure OpenAI (GPT-4 family) with content filters |
| Retrieval | Keyword over markdown | Azure AI Search with hybrid + semantic ranker |
| SQL | JSON file | SQL Server / Azure SQL with parameterized queries + row-level security |
| PII | Regex/keyword | Azure AI Language PII detection + DLP policies |
| Logging | stdout | Application Insights + SIEM (Microsoft Sentinel) |
| Compliance | N/A | HIPAA / CJIS / IRS-1075 / WaTech OCIO 141.10 review |

## Component Diagram

```
src/backend/app.py                 ── HTTP entrypoint
src/backend/services/role_guard.py ── access control
src/backend/services/grounding.py  ── retrieval
src/backend/services/sql_mock.py   ── mocked SQL
src/backend/agents/*.py            ── agent logic
src/frontend/index.html            ── UI shell
src/frontend/app.js                ── chat + role toggle
```
