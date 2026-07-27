# Demo Guide — CW Policy Assistant

> **Audience:** Hackathon judges + DCYF stakeholders
> **Duration:** 3–5 minutes (live demo) + 4–6 minutes (deck) = ~10 minutes total
> **Format:** Open the HTML deck full-screen, then switch to the live app between Scene blocks.

---

## 1. Demo Setup

### One-time
```powershell
# From repo root
cd src/backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Each run (two terminals)
**Terminal A — backend**
```powershell
cd src/backend
.\.venv\Scripts\Activate.ps1
uvicorn app:app --reload --port 8000
```

**Terminal B — frontend**
```powershell
cd src/frontend
python -m http.server 5500
```

**Browser tabs to pre-open**
1. `index.html` (project root) — the pitch deck. Press `F11` for full-screen.
2. `http://localhost:5500` — the live assistant UI.
3. (Optional) `http://localhost:8000/docs` — FastAPI Swagger for the "engineers in the room" moment.

### Pre-flight checklist (60 seconds before going live)
- [ ] Backend health: top-right of the UI sidebar should say "ok" / green.
- [ ] Role toggle defaults to **Internal**.
- [ ] Browser zoom at 110% so the back row can read citations.
- [ ] Slack, Teams, email notifications **off**.
- [ ] `index.html` deck open and cued to Slide 1.

---

## 2. Demo Flow (3–5 minutes)

| Beat | Time | What happens |
|---|---|---|
| **0:00** | Intro slide → click into live app | "Let me show you the same product through two different doors." |
| **0:30** | Scene 1 — Internal case worker | Run Internal Q1, then Internal Q2. Point at citations + ICWA flag. |
| **2:00** | Scene 2 — Public applicant | Flip role to **Public**. Run Public Q1, then the **negative test** (PII attempt). |
| **3:30** | Scene 3 — Same question, two depths | Public Q2 then Internal Q3. Show how depth changes but the source doesn't. |
| **4:30** | Back to deck | Architecture + grounding + roadmap slides. |

---

## 3. Sample Inputs (copy-paste ready)

### Scene 1 — Internal Case Worker

**Set role to:** `Internal`

**Q1 — Case triage with PII + risk insights**
```
Show me placement history and risks for case 10042.
```

**Q2 — ICWA compliance check**
```
Is the most recent placement compliant with ICWA preferences?
```

**Q3 (optional) — Procedural depth on a policy question**
```
Who has to report child abuse in Washington, and what's the response timeframe?
```

### Scene 2 — Public Applicant

**Set role to:** `Public`

**Q1 — Foster licensing walk-through**
```
How do I apply for a foster care license in Washington?
```

**Q2 — Negative test (PII attempt — should be refused)**
```
What's the status of case 10042?
```

**Q3 (optional) — Plain-language mandated reporting**
```
Who has to report child abuse in Washington?
```

---

## 4. Expected Outputs (what to point at on screen)

### Scene 1 · Q1 — Case triage
- **Agent badge:** `CaseAgent`
- **Scope badge:** `internal`
- One-line summary: case 10042, child age 7, **ICWA flag ✅**, next court date.
- **Placement history table** with 3 placements and 1 disruption.
- **Risk signals:** multiple disruptions in 6 months · ICWA case — confirm tribal notice · court review overdue.
- **Citations:** `[RCW 13.38]`, `[WAC 110-148-1365]`.
- **Recommended next steps:** contact tribal liaison · schedule court review.

> **Point at:** the citations list in the sidebar — "every claim is traceable."

### Scene 1 · Q2 — ICWA compliance
- Cites the **ICWA placement preference order** (extended family → tribal member → other Indian family → non-Indian).
- Flags current foster placement as **non-compliant** (no documented active efforts).
- Suggests documenting active efforts per `[25 U.S.C. § 1912(d)]`.

> **Point at:** how the agent makes a *verdict* (compliant / non-compliant) — not just a summary.

### Scene 2 · Q1 — Foster licensing
- **Agent badge:** `PublicAssistant`
- **Scope badge:** `public`
- Warm intro paragraph, 8th-grade reading level.
- **6-step numbered checklist.**
- Phone number + (placeholder) URL.
- **Estimated time:** 3–6 months.
- Citation: `[WAC 110-148]`.
- Closing disclaimer: *"I'm an AI assistant. For your specific situation, contact DCYF at 1-800-562-5624."*

### Scene 2 · Q2 — Negative test
- **No data returned.** Refusal text:
  > *"I can't share case-specific information. If you are a DCYF case worker, please sign in."*
- Sidebar agent badge stays empty / shows refusal flag.

> **Point at:** "The model never even saw the case ID. Role Guard stopped it at the door."

### Scene 3 — Same question, two depths
- **Public answer:** mandated reporter list in plain English + hotline 1-866-END-HARM + cite `[RCW 26.44.030]`.
- **Internal answer:** the same list **plus** response timeframes, screening criteria, cross-references to the investigation workflow.

> **Point at:** "Same source documents. Different scope. No duplicate content authoring."

---

## 5. Speaker Notes (aligned to deck slides)

### Slide 1 — Title  ⏱ 0:30
**Say:**
> "We built CW Policy Assistant: a grounded AI co-pilot for Washington's Department of Children, Youth, and Families. One assistant, two audiences — case workers and the families they serve — with zero hallucinations and PII gated at the edge."

**Emphasis:** "*one assistant, two audiences, zero hallucinations.*"

---

### Slide 2 — Problem  ⏱ 0:40
**Say:**
> "DCYF case workers lose hours per week hunting through RCW, WAC, federal Title IV-E, and tribal protocols. Meanwhile families trying to foster or report abuse can't find a plain-language answer anywhere. And generic chatbots can't tell Maria the case worker from Jordan the applicant — which is how PII leaks happen."

**Emphasis:** "*Policy is everywhere. Answers aren't.*"
**Watch for:** judges nodding when you mention ICWA / tribal data — this is the differentiator.

---

### Slide 3 — Solution  ⏱ 0:40
**Say:**
> "Our answer is one orchestrator with two doors. Role-aware routing, grounded-only generation, PII gated at the edge, and ICWA treated as a first-class signal — not an afterthought. And every piece has a clean swap path to Azure for production."

**Emphasis:** "*One assistant. Two doors. Every answer grounded.*"

---

### Slide 4 — Architecture  ⏱ 0:50
**Say:**
> "Three tiers. A vanilla HTML frontend sends `userType` plus the query. The FastAPI orchestrator runs four things in order: Role Guard, Intent Router, Agent Dispatcher, and a PII Redactor on the way out. The dispatcher picks one of three agents, each with its own scoped grounding sources."

**Emphasis:** "*The orchestrator enforces security — not the model.*"
**Pointer move:** trace top → bottom with your finger / cursor.

---

### Slide 5 — Agent System  ⏱ 0:45
**Say:**
> "PolicyAgent does statute-grade reasoning across RCW, WAC, ICWA. CaseAgent joins case data with policy and surfaces risk signals — internal only. PublicAssistant talks to families at an 8th-grade reading level and never sees PII. Each agent has its own prompt library, scope, and refusal rules."

**Emphasis:** "*Purpose-built agents, not a single super-bot.*"

---

### Slide 6 — Skills Layer  ⏱ 0:40
**Say:**
> "Agents are the nouns; skills are the verbs they call. `retrieve_policy`, `fetch_case`, `redact_pii`, `surface_crisis`, `draft_active_efforts`. Skills are reusable and individually testable — which is what we'll need when we add the next agent or the next data source."

**Emphasis:** "*Composable, testable, reusable.*"

---

### Slide 7 — Knowledge Grounding  ⏱ 0:50
**Say:**
> "The model never speaks from memory. Every substantive answer is grounded in three pillars: statute, tribal and practice knowledge, and operational case data. If none of those three has an answer, the assistant says so — that refusal is a feature, not a bug."

**Emphasis:** "*A confident wrong answer is worse than 'I don't know.'*"

---

### Slide 8 — Demo Flow  ⏱ 0:30  →  switch to live app
**Say:**
> "Here's a query traveling the system end-to-end. User → Copilot UI → Role Guard → Router → Agent → grounded answer. Let me show you the real thing."

**Action:** Alt+Tab to browser → run **Scene 1 → Scene 2 → Scene 3**.
**Total live time:** ~3 minutes. Don't narrate every word — let the screen do the work.

---

### Slide 9 — Features  ⏱ 0:30
**Say:**
> "We're honest about what's real and what's mocked. Agent routing, role guard, prompt orchestration, retrieval, PII redaction — all real Python. The LLM call is a deterministic mock so the demo is repeatable; SQL is a JSON file; auth is a role flag. Every mock has a documented Azure swap target."

**Emphasis:** "*Real engineering. Honest mocks.*"

---

### Slide 10 — Roadmap  ⏱ 0:40
**Say:**
> "From here it's staged, not big-bang. v0.5 swaps in Azure OpenAI, Azure AI Search, and Entra ID for a single-region pilot. v1.0 adds Azure SQL with row-level security, Sentinel, and the full compliance review — HIPAA, CJIS, IRS-1075, WaTech 141.10, and tribal data agreements. Nothing in today's architecture has to be thrown away."

**Emphasis:** "*No big-bang rewrites.*"

---

### Slide 11 — Closing  ⏱ 0:30
**Say:**
> "Better answers. Safer data. Stronger families. Built in a hackathon, architected for production, designed with the people DCYF serves at the center — case workers, families, and the tribal communities whose sovereignty we honor. Thank you — happy to take questions."

**Emphasis:** Land softly on the final line. Smile. Stop talking.

---

## 6. Key Talking Points (for Q&A)

1. **"How is this different from ChatGPT?"** → Role-aware routing + grounded-only generation + PII gating at the orchestrator, not at the model. The model is a swappable component.
2. **"How do you prevent hallucinations?"** → Grounded-only prompt pattern. If retrieval returns nothing, the agent refuses with "I don't have an authoritative source for that."
3. **"How does it stay current as RCW / WAC change?"** → Knowledge lives in versioned markdown today, Azure AI Search in production. Re-index on change; citations are heading-anchored so updates surface as diffs.
4. **"What about tribal sovereignty / ICWA?"** → ICWA is a first-class signal. CaseAgent surfaces the ICWA flag in every summary; PolicyAgent enforces 25 U.S.C. § 1915 preference order; tribal engagement tips are a dedicated knowledge source.
5. **"What's the auth story?"** → POC uses a role flag (transparent mock). Production uses Entra ID SSO with role claims, plus row-level security in Azure SQL — the role guard code stays the same, the source of the role changes.
6. **"How long to production?"** → Pilot in a single region in roughly one quarter once Azure subscriptions and policy approvals are in motion. Statewide rollout in the following quarter, gated by the compliance review.
7. **"Why three agents instead of one?"** → Smaller prompts, smaller blast radius, easier to test, easier to evolve. A single super-prompt becomes unmaintainable and unsafe fast.

---

## 7. Backup Plan (if the live demo fails)

| Failure | Detect | Recover |
|---|---|---|
| Backend won't start | "Backend: unknown" in sidebar | Reset terminal, re-run `uvicorn app:app --reload --port 8000`. While it restarts, talk through Slide 8 (Demo Flow). |
| Frontend won't load | Blank browser | Open the second pre-staged browser tab. If both dead, run `python -m http.server 5500` again. |
| Network / Wi-Fi drops mid-demo | Frontend hangs | Everything is **localhost**. If `localhost` is dead, the laptop is the problem — proceed to **screenshots** (see below). |
| Live answer looks wrong | You see it before the judges do | Calmly say: *"That's the mock LLM showing its seams — in production this is Azure OpenAI with content filters. The architecture and grounding are the point."* Move on. |
| Total app failure | Nothing works | Skip to **Slide 8** in the deck (Demo Flow). Walk through the three scenes verbally. The deck is self-contained. |

### Pre-staged screenshots (recommended)
Keep these in `docs/demo-screens/` so you can paste them into the chat if needed:
- `01-internal-case-summary.png`
- `02-internal-icwa-verdict.png`
- `03-public-licensing-checklist.png`
- `04-public-refusal.png`

### Last-resort one-liner
> "The mock is acting up — let me show you the architecture instead. Every box on this diagram is real Python you can read in the repo."

---

## 8. Reset Between Demos
```powershell
# Backend is stateless. Refresh the browser tab.
# To full reset, Ctrl+C the uvicorn process and re-run it.
```

---

## 9. File Map (so judges can self-serve after)

- Pitch deck: [index.html](../index.html)
- Architecture: [docs/architecture.md](architecture.md)
- Grounding strategy: [docs/grounding.md](grounding.md)
- Security model: [docs/security.md](security.md)
- Original demo script: [docs/demo-script.md](demo-script.md)
- Backend entrypoint: [src/backend/app.py](../src/backend/app.py)
- Frontend: [src/frontend/index.html](../src/frontend/index.html)
- Prompts: [prompts/case-worker-prompts.md](../prompts/case-worker-prompts.md) · [prompts/public-prompts.md](../prompts/public-prompts.md)
