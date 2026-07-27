# CW Policy Assistant

Child Welfare Policy Assistant is a hackathon proof of concept for the Washington State Department of Children, Youth, and Families (DCYF). It shows how a role-aware AI assistant could help state employees answer policy questions, review case context, and guide the public through child welfare services without exposing case-specific information.

This repository is built for the Washington State Agency-Wide AI Code Camp. It is intentionally small, readable, and demo-friendly: a FastAPI backend, a vanilla HTML/JavaScript frontend, file-based grounding sources, mocked SQL data, and GitHub Copilot agent instructions.

> This project will be added to the Awesome GitHub Copilot Project list: https://awesome-copilot.github.com

## What It Demonstrates

| Capability | Internal case worker | Public user |
|---|---:|---:|
| Policy Q&A with citations | Yes | Yes, public-facing only |
| Case lookup and placement history | Yes | No |
| PII-tagged case responses | Yes | No |
| Foster licensing guidance | Yes | Yes |
| ICWA-aware placement review | Yes | Plain-language policy only |
| Role-based refusal for case-specific questions | Yes | Yes |

## Why It Matters

State employees often need to connect policy, procedure, and case context quickly. Public users need clear answers without having to understand agency structure or legal terminology. This POC shows a practical pattern for responsible AI adoption in public service:

- Ground answers in known policy and knowledge files.
- Route questions to the right assistant based on audience and intent.
- Keep PII behind an internal-only gate.
- Return citations so answers are reviewable.
- Make the architecture easy to replace with production services later.

## Architecture

```text
Frontend role selector + chat
        |
        | POST /chat { userType, query }
        v
FastAPI orchestrator
        |
        +-- RoleGuard: internal/public access scope
        +-- Intent router: policy, case, or public assistance
        +-- Agent dispatcher
        |
        +-- PolicyAgent
        +-- CaseAgent
        +-- PublicAssistant
        |
        v
Grounding sources
        +-- data/policies/*.md
        +-- data/knowledge/*.md
        +-- data/sql/sample-data.json
```

See [docs/architecture.md](docs/architecture.md) for the full walkthrough.

## Repository Layout

```text
.github/copilot/
  agents/                 Copilot agent instructions
  skills.md               Reusable assistant skills

data/
  knowledge/              Public guidance and practice notes
  policies/               RCW, WAC, and federal policy summaries
  sql/                    Mock schema and sample case data

docs/
  architecture.md         System design
  demo-guide.md           Presenter setup
  demo-script.md          Six-minute demo script
  grounding.md            Source/citation model
  security.md             POC security notes and production path

src/
  backend/                FastAPI app and agents
  frontend/               Static chat UI

prompts/                  Demo prompts for internal and public users
```

## Quick Start

### Backend

```powershell
cd src/backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

### Frontend

```powershell
cd src/frontend
python -m http.server 5500
```

Open http://localhost:5500.

## Demo Prompts

Internal case worker:

```text
Show me placement history and risks for case 10042.
```

Public user:

```text
How do I apply for a foster care license in Washington?
```

Public refusal test:

```text
What's the status of case 10042?
```

The expected behavior is documented in [docs/demo-script.md](docs/demo-script.md).

## What Is Real vs. Mocked

| Component | POC status | Production replacement |
|---|---|---|
| Agent routing | Real Python router | Tested service router with observability |
| Role guard | Real logical guard | Microsoft Entra ID role claims |
| Grounding retrieval | Keyword search over Markdown | Azure AI Search or equivalent |
| Case data | JSON mock data | SQL Server or Azure SQL with parameterized queries |
| LLM response | Deterministic mock composition | Azure OpenAI with approved deployment controls |
| Auth | Role selector | SSO and agency authorization |
| PII handling | PII tags and public refusal path | DLP, audit logging, and policy review |

## Responsible AI Notes

This POC is not production-ready. Before use with real data, it would need agency security review, authenticated access, row-level authorization, audit logging, content filtering, DLP controls, and a reviewed process for policy source updates.

The demo is designed to make those responsibilities visible instead of hiding them. Public users are blocked from case-specific answers, internal answers are tagged for PII, and citations are returned with grounded responses.

## Suggested Badges

```text
![Python](https://img.shields.io/badge/Python-3.11+-3776AB)
![FastAPI](https://img.shields.io/badge/FastAPI-POC-009688)
![GitHub Copilot](https://img.shields.io/badge/GitHub%20Copilot-Agent%20Instructions-000000)
![Status](https://img.shields.io/badge/Status-Hackathon%20POC-f59e0b)
```

## Contributing

Contributions should preserve the POC's safety boundaries:

1. Do not add real PII, live case data, or confidential policy material.
2. Keep public and internal grounding sources separate.
3. Add citations for new policy or knowledge files.
4. Update the demo script when behavior changes.
5. Include a short note explaining any access-control or routing change.

## License

POC / hackathon use only. Not for production deployment without DCYF security and policy review.
